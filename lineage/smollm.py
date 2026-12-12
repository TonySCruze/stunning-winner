"""CPU native-final-block training and explicit response evaluation."""
import hashlib
from pathlib import Path
import re
import shutil
import time

from naturalstudy.config import MODEL
from naturalstudy.prepare import fingerprints
from sequence5.study import torch, AutoTokenizer, AutoModelForCausalLM, rest_hash
from naturalstudy.study import state_hash
from .store import canonical
from .scoring import score, validate_response_mode


class SmolLM:
    parameters = 134515008

    def __init__(self):
        reference = fingerprints()
        self.signature = dict(name="smollm2-instruct-final-block-v1", parameters=self.parameters,
                              reference=hashlib.sha256(canonical(reference).encode()).hexdigest(),
                              implementation={name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                                              for name in ("smollm.py", "engine.py", "store.py", "scoring.py")},
                              evaluation=dict(greedy=True, max_new_tokens=128, scorer="meaning-v2"))
        torch.set_num_threads(2)
        torch.use_deterministic_algorithms(True)
        self.tokenizer = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
        self.model = AutoModelForCausalLM.from_pretrained(MODEL, local_files_only=True, dtype=torch.float32)
        self.model.requires_grad_(False)
        self.layer = self.model.model.layers[-1]
        if sum(p.numel() for p in self.model.parameters()) != self.parameters:
            raise ValueError("Unexpected neural parameter count")
        self.fixed = rest_hash(self.model, self.layer)
        self.original = {k: v.detach().clone() for k, v in self.layer.state_dict().items()}

    def export(self, destination, source=None):
        self.layer.load_state_dict(self.original)
        if source is not None:
            checkpoint = torch.load(source, map_location="cpu", weights_only=True)
            self.layer.load_state_dict(checkpoint["layer"], strict=True)
            if "after" in checkpoint and checkpoint["after"] != state_hash(self.layer):
                raise ValueError("Imported research checkpoint has inconsistent layer hash")
        self._save(destination)

    def _save(self, path):
        if rest_hash(self.model, self.layer) != self.fixed:
            raise ValueError("Frozen neural parameters changed")
        if not all(torch.isfinite(p).all() for p in self.layer.parameters()):
            raise ValueError("Non-finite candidate weights")
        torch.save(dict(backend=self.signature, layer=self.layer.state_dict(),
                        after=state_hash(self.layer), fixed=self.fixed), path)

    def validate(self, path):
        checkpoint = torch.load(path, map_location="cpu", weights_only=True)
        identity = ("name", "parameters", "reference")
        if any(checkpoint["backend"][key] != self.signature[key] for key in identity) or checkpoint["fixed"] != self.fixed:
            raise ValueError("Checkpoint backend or frozen parameter mismatch")
        if rest_hash(self.model, self.layer) != self.fixed:
            raise ValueError("Frozen model parameters differ from the reference")
        self.layer.load_state_dict(checkpoint["layer"], strict=True)
        if state_hash(self.layer) != checkpoint["after"]:
            raise ValueError("Layer tensor fingerprint mismatch")
        if not all(torch.isfinite(p).all() for p in self.layer.parameters()):
            raise ValueError("Non-finite checkpoint")

    @staticmethod
    def validate_training(config):
        if set(config) != {"steps", "learning_rate"}:
            raise ValueError("Training requires steps and learning_rate")
        if type(config["steps"]) is not int or not 1 <= config["steps"] <= 256:
            raise ValueError("Steps must be between one and 256")
        if not isinstance(config["learning_rate"], (int, float)) or not 0 < config["learning_rate"] <= .001:
            raise ValueError("Learning rate must be positive and at most .001")

    def train(self, parent, experiences, config, work):
        self.validate_training(config)
        for row in experiences:
            validate_response_mode(row)
        self.validate(parent)
        self.layer.requires_grad_(True)
        optimizer = torch.optim.AdamW(self.layer.parameters(), lr=config["learning_rate"])
        started = time.monotonic()
        history = []
        try:
            for step in range(config["steps"]):
                if time.monotonic() - started >= 1800:
                    raise TimeoutError("Candidate training reached 30 minutes")
                if shutil.disk_usage(work).free < 1_500_000_000:
                    raise OSError("Checkpoint write reserve is unavailable")
                row = experiences[step % len(experiences)]
                messages = [dict(role="user", content=row["question"])]
                prefix = self.tokenizer.apply_chat_template(messages, add_generation_prompt=True,
                                                           return_tensors="pt")
                messages.append(dict(role="assistant", content=row["answer"]))
                ids = self.tokenizer.apply_chat_template(messages, return_tensors="pt")
                if ids.numel() > 512 or not torch.equal(ids[:, :prefix.shape[1]], prefix):
                    raise ValueError("Training example exceeds budget or chat prefix differs")
                labels = ids.clone()
                labels[:, :prefix.shape[1]] = -100
                self.model.train()
                optimizer.zero_grad()
                loss = self.model(input_ids=ids, labels=labels).loss
                loss.backward()
                torch.nn.utils.clip_grad_norm_(self.layer.parameters(), 1, error_if_nonfinite=True)
                optimizer.step()
                history.append(dict(step=step, experience=row["id"], tokens=ids.numel(),
                                    loss=float(loss.detach())))
            path = Path(work) / "candidate.pt"
            self._save(path)
            return path, dict(history=history, training_tokens=sum(r["tokens"] for r in history),
                              seconds=time.monotonic() - started,
                              parameters=self.parameters, trainable=3540096)
        finally:
            self.layer.requires_grad_(False)

    @staticmethod
    def normalized(text):
        return " ".join(re.findall(r"[a-z0-9]+", text.lower()))

    def respond(self, checkpoint, messages, max_new_tokens=128):
        if not 1 <= max_new_tokens <= 256 or not messages or any(
            m.get("role") not in ("user", "assistant", "system") or not isinstance(m.get("content"), str)
            for m in messages
        ):
            raise ValueError("Invalid bounded conversation")
        self.validate(checkpoint)
        self.model.eval()
        with torch.inference_mode():
            ids = self.tokenizer.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt")
            if ids.numel() > 2048:
                raise ValueError("Conversation exceeds 2048 tokens; start a new session")
            started = time.monotonic()
            output = self.model.generate(input_ids=ids, attention_mask=torch.ones_like(ids),
                                         do_sample=False, max_new_tokens=max_new_tokens)[0, ids.numel():]
            eos = self.model.generation_config.eos_token_id
            return dict(text=self.tokenizer.decode(output, skip_special_tokens=True),
                        input_tokens=ids.numel(), generated_tokens=len(output),
                        capped=output[-1].item() not in (eos if isinstance(eos, list) else [eos]),
                        seconds=time.monotonic() - started)

    def evaluate(self, checkpoint, probes):
        for probe in probes:
            validate_response_mode(probe)
        self.validate(checkpoint)
        self.model.eval()
        outcomes = {}
        with torch.inference_mode():
            for probe in probes:
                inputs = self.tokenizer.apply_chat_template(
                    [dict(role="user", content=probe["question"])], add_generation_prompt=True,
                    return_tensors="pt")
                if inputs.numel() > 512:
                    raise ValueError("Evaluation question exceeds 512-token budget")
                output = self.model.generate(input_ids=inputs, attention_mask=torch.ones_like(inputs),
                                             do_sample=False, max_new_tokens=128)
                response = self.tokenizer.decode(output[0, inputs.shape[1]:], skip_special_tokens=True)
                outcomes[probe["id"]] = dict(text=response, **score(response, probe),
                    input_tokens=inputs.numel(), generated_tokens=output.shape[1] - inputs.shape[1])
        return outcomes
