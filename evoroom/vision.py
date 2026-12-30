"""CPU-only multimodal Qwen3.5-0.8B vision bridge for EvoRoom v0.

Uses exact Qwen2VL/Qwen3.5 patch preprocessing in pure PyTorch + PIL so no
torchvision install is required.
"""
from pathlib import Path
from io import BytesIO
import base64
import gc
import time

MODEL_DIR = Path("models/Qwen3.5-0.8B")
MODEL_ARMS = (
    "stock",
    "genesis20-lineage-trained",
    "08-fresh-trained",
    "08-lineage-base",
    "08-lineage-trained",
    "spatial-single-frame",
    "spatial-three-frame",
)
PATCH_SIZE = 16
TEMPORAL_PATCH_SIZE = 2
MERGE_SIZE = 2
TARGET_SIDE = 224  # multiple of 32 -> 14x14 patches -> 7x7 = 49 visual tokens

SYSTEM_PROMPT = (
    "You control a small toy robot in a 3D playroom using your first-person camera. "
    "Choose exactly ONE action from: move_forward, move_back, turn_left, turn_right, "
    "look_up, look_down, pick_up, drop, press, done. Reply with only the action name."
)


def build_user_text(
    goal_text: str,
    last_feedback: str = "",
    holding: str | None = None,
    mentor_tip: str = "",
    episode_history: str = "",
) -> str:
    text = f"Goal: {goal_text}\nHolding: {holding or 'nothing'}\nLast feedback: {last_feedback}"
    history = episode_history.strip()
    if history:
        text += (
            "\nEpisode history (oldest first). Use outcomes to adapt; avoid repeating "
            "rejected actions without new evidence:\n"
            f"{history}"
        )
    tip = mentor_tip.strip()
    if tip:
        text += f"\nMentor tip: {tip}"
    return text


def _compact_history_value(value: object, limit: int) -> str:
    text = " ".join(str(value).split())
    if len(text) > limit:
        return text[: limit - 3] + "..."
    return text


def format_episode_history(trace: list[dict]) -> str:
    rows = []
    for entry in trace:
        meta = entry.get("meta")
        model_arm = meta.get("model_arm") if isinstance(meta, dict) else None
        source = meta.get("actor") if isinstance(meta, dict) else None
        actor = f"model/{model_arm}" if model_arm else source or "manual"
        action = _compact_history_value(entry.get("raw", ""), 120)
        feedback = _compact_history_value(entry.get("feedback", ""), 200)
        result = "accepted" if entry.get("ok") else "rejected"
        goal = "goal met" if entry.get("goal_met") else "goal not met"
        rows.append(
            f"{entry.get('step', '?')}. {actor}: {action} -> {result}; "
            f"feedback: {feedback}; {goal}."
        )
    return "\n".join(rows)


def preprocess_pil(img, side: int = TARGET_SIDE):
    """Exact bit-for-bit Qwen2VL patch packing in pure PyTorch + PIL."""
    import torch
    from PIL import Image

    if side % (PATCH_SIZE * MERGE_SIZE) != 0:
        raise ValueError(f"side must be divisible by {PATCH_SIZE * MERGE_SIZE}")
    im = img.convert("RGB").resize((side, side), Image.BICUBIC)
    raw = torch.frombuffer(bytearray(im.tobytes()), dtype=torch.uint8).view(side, side, 3)
    x = raw.permute(2, 0, 1).float().div(255.0).sub(0.5).div(0.5)  # (C, H, W)
    x = x.unsqueeze(0).unsqueeze(0)  # (1, 1, C, H, W)
    patches = torch.cat([x, x.repeat(1, TEMPORAL_PATCH_SIZE - 1, 1, 1, 1)], dim=1)
    bsz, t_frames, ch = patches.shape[:3]
    grid_t = t_frames // TEMPORAL_PATCH_SIZE
    grid_h = side // PATCH_SIZE
    grid_w = side // PATCH_SIZE
    patches = patches.view(
        bsz,
        grid_t,
        TEMPORAL_PATCH_SIZE,
        ch,
        grid_h // MERGE_SIZE,
        MERGE_SIZE,
        PATCH_SIZE,
        grid_w // MERGE_SIZE,
        MERGE_SIZE,
        PATCH_SIZE,
    )
    patches = patches.permute(0, 1, 4, 7, 5, 8, 3, 2, 6, 9)
    flat = patches.reshape(
        grid_t * grid_h * grid_w,
        ch * TEMPORAL_PATCH_SIZE * PATCH_SIZE * PATCH_SIZE,
    )
    grid_thw = torch.tensor([[grid_t, grid_h, grid_w]], dtype=torch.long)
    visual_tokens = grid_t * (grid_h // MERGE_SIZE) * (grid_w // MERGE_SIZE)
    return flat, grid_thw, visual_tokens


def preprocess_image_sequence(images):
    import torch

    if not images:
        raise ValueError("At least one image is required")
    processed = [preprocess_pil(image) for image in images]
    return (
        torch.cat([item[0] for item in processed], dim=0),
        torch.cat([item[1] for item in processed], dim=0),
        sum(item[2] for item in processed),
    )


class VisionEngine:
    def __init__(self, model_dir: Path = MODEL_DIR, threads: int = 3):
        self.model_dir = Path(model_dir)
        self.threads = threads
        self.model = None
        self.tokenizer = None
        self.load_seconds = None
        self.param_count = 0
        self.loaded_arm = None

    def _release(self) -> None:
        self.model = None
        self.tokenizer = None
        self.loaded_arm = None
        self.load_seconds = None
        self.param_count = 0
        gc.collect()

    def load(self, model_arm: str = "stock") -> None:
        if model_arm not in MODEL_ARMS:
            raise ValueError(f"Unknown EvoRoom model arm: {model_arm}")
        if self.model is not None and self.loaded_arm == model_arm:
            return
        if self.model is not None:
            self._release()

        t0 = time.perf_counter()
        if model_arm == "stock":
            import sys
            sys.path.insert(0, str(Path("runs/qwen-deps").resolve()))
            import torch
            import transformers as hf

            torch.set_num_threads(self.threads)
            self.tokenizer = hf.AutoTokenizer.from_pretrained(self.model_dir, local_files_only=True)
            self.model = hf.Qwen3_5ForConditionalGeneration.from_pretrained(
                self.model_dir, dtype=torch.bfloat16, local_files_only=True
            ).float().eval()
            self.model.requires_grad_(False)
            self.param_count = sum(p.numel() for p in self.model.parameters())
        elif model_arm == "genesis20-lineage-trained":
            from autoresearch.runner import digest, read
            from genesis20.model import BASE as BASE20, MLP as MLP20
            from genesis21.model import load as load_arm, restore

            choices = read(Path("research/GENESIS-20-choices.json"))
            choices21 = read(Path("research/GENESIS-21-choices.json"))
            if (choices["parent"], choices["mlp"]) != (choices21["parent"], choices21["mlp"]):
                raise ValueError("GENESIS-20 and GENESIS-21 lineage parents do not match")
            for path, expected in ((BASE20, choices["parent"]), (MLP20, choices["mlp"])):
                if digest(path) != expected:
                    raise ValueError(f"GENESIS-20 parent checkpoint hash mismatch: {path}")
            checkpoint = Path("runs/GENESIS-20/08-lineage-trained.pt")
            if digest(checkpoint) != choices["hashes"].get(checkpoint.name):
                raise ValueError(f"GENESIS-20 adapter checkpoint hash mismatch: {checkpoint}")

            self.model, self.tokenizer, size = load_arm("08-lineage-base", device="cpu")
            import torch

            weights = torch.load(checkpoint, weights_only=True, map_location="cpu")["adapter"]
            mapped = {
                key.replace("model.layers.", "model.language_model.layers."): value
                for key, value in weights.items()
            }
            restore(self.model, mapped)
            self.param_count = size["total"]
        elif model_arm in ("spatial-single-frame", "spatial-three-frame"):
            from autoresearch.runner import digest, read
            from genesis21.model import BASE, MLP, load as load_arm, restore

            choices = read(Path("research/GENESIS-22-choices.json"))
            if digest(BASE) != choices["parent"] or digest(MLP) != choices["mlp"]:
                raise ValueError("GENESIS-22 inherited lineage checkpoint hash mismatch")
            checkpoint = Path("runs/GENESIS-22") / f"{model_arm}.pt"
            if digest(checkpoint) != choices["hashes"].get(checkpoint.name):
                raise ValueError(f"GENESIS-22 adapter checkpoint hash mismatch: {checkpoint}")
            self.model, self.tokenizer, size = load_arm("08-lineage-base", device="cpu")
            import torch

            weights = torch.load(checkpoint, weights_only=True, map_location="cpu")["adapter"]
            restore(self.model, weights)
            self.param_count = size["total"]
        else:
            from autoresearch.runner import digest, read
            from genesis21.model import BASE, MLP, TRAIN, load as load_arm

            choices = read(Path("research/GENESIS-21-choices.json"))
            if model_arm in ("08-lineage-base", "08-lineage-trained"):
                for path, expected in ((BASE, choices["parent"]), (MLP, choices["mlp"])):
                    actual = digest(path)
                    if actual != expected:
                        raise ValueError(f"GENESIS-21 parent checkpoint hash mismatch: {path}")
            checkpoint = None
            if model_arm in TRAIN:
                checkpoint = Path("runs/GENESIS-21") / f"{model_arm}.pt"
                expected = choices["hashes"].get(checkpoint.name)
                if expected is None or digest(checkpoint) != expected:
                    raise ValueError(f"GENESIS-21 adapter checkpoint hash mismatch: {checkpoint}")
            self.model, self.tokenizer, size = load_arm(model_arm, checkpoint, device="cpu")
            self.param_count = size["total"]

        self.loaded_arm = model_arm
        self.load_seconds = round(time.perf_counter() - t0, 2)

    def decode_image(self, data_url_or_b64: str):
        from PIL import Image

        raw = data_url_or_b64.split(",", 1)[1] if "," in data_url_or_b64 else data_url_or_b64
        blob = base64.b64decode(raw)
        img = Image.open(BytesIO(blob)).convert("RGB")
        return img, blob

    def act(
        self,
        img,
        goal_text: str,
        last_feedback: str = "",
        holding: str | None = None,
        max_new_tokens: int = 12,
        system_prompt: str = SYSTEM_PROMPT,
        mentor_tip: str = "",
        model_arm: str = "stock",
        episode_history: str = "",
        prior_images: tuple | list = (),
    ) -> dict:
        import torch
        from genesis11.usage import peak_bytes

        self.load(model_arm)
        tok = self.tokenizer
        t0 = time.perf_counter()
        images = [*prior_images, img]
        if model_arm == "spatial-single-frame":
            images = [img]
        if model_arm in ("spatial-single-frame", "spatial-three-frame"):
            from genesis22.model import MAX_NEW_TOKENS, SYSTEM_PROMPT, parse_response

            system_prompt = SYSTEM_PROMPT
            max_new_tokens = MAX_NEW_TOKENS
        if model_arm != "stock":
            from genesis21.model import predict_vision

            result = predict_vision(
                self.model,
                tok,
                img,
                goal_text,
                last_feedback,
                holding,
                max_new_tokens=max_new_tokens,
                mentor_tip=mentor_tip,
                system_prompt=system_prompt,
                episode_history=episode_history,
                prior_images=images[:-1],
            )
            result_data = {
                "text": result["text"],
                "input_tokens": result["inputs"],
                "visual_tokens": result["visual_tokens"],
                "image_count": result["image_count"],
                "output_tokens": result["tokens"],
                "seconds": round(time.perf_counter() - t0, 2),
                "load_seconds": self.load_seconds,
                "peak_gib": round(peak_bytes() / (1024 ** 3), 2),
                "params": self.param_count,
                "device": "CPU (no CUDA)",
                "mentor_tip": mentor_tip.strip(),
                "model_arm": model_arm,
                "episode_history_steps": episode_history.count("\n") + 1 if episode_history else 0,
                "prior_image_count": max(0, result["image_count"] - 1),
            }
            if model_arm in ("spatial-single-frame", "spatial-three-frame"):
                parsed = parse_response(result["text"])
                result_data.update(parsed, self_report=result["text"])
            return result_data
        pixel_values, image_grid_thw, visual_tokens = preprocess_image_sequence(images)
        user_text = build_user_text(goal_text, last_feedback, holding, mentor_tip, episode_history)
        if len(images) > 1:
            user_text = (
                f"Visual sequence: {len(images)} frames in chronological order; "
                "the final frame is the current view.\n" + user_text
            )
        messages = [
            {"role": "system", "content": [{"type": "text", "text": system_prompt}]},
            {
                "role": "user",
                "content": ([{"type": "image"} for _ in images]
                            + [{"type": "text", "text": user_text}]),
            },
        ]
        prompt = tok.apply_chat_template(
            messages, enable_thinking=False, add_generation_prompt=True, tokenize=False
        )
        placeholder = "<|image_pad|>"
        if prompt.count(placeholder) == len(images):
            per_image_tokens = visual_tokens // len(images)
            prompt = prompt.replace(placeholder, placeholder * per_image_tokens)
        elif placeholder in prompt:
            raise ValueError("Chat template did not preserve one image placeholder per frame")
        else:
            image_segments = "".join(
                f"<|vision_start|>{placeholder * (visual_tokens // len(images))}<|vision_end|>\n"
                for _ in images
            )
            prompt = prompt.replace(
                user_text,
                f"{image_segments}{user_text}",
                1,
            )
        encoded = tok(prompt, return_tensors="pt", add_special_tokens=False)
        img_tok_id = getattr(self.model.config, "image_token_id", 248056)
        found_visual = int((encoded["input_ids"] == img_tok_id).sum().item())
        assert found_visual == visual_tokens, f"Expected {visual_tokens} image tokens, got {found_visual}"

        stops = list(dict.fromkeys([
            tok.eos_token_id,
            tok.convert_tokens_to_ids("<|im_end|>"),
            tok.convert_tokens_to_ids("<|endoftext|>"),
        ]))
        width = encoded["input_ids"].shape[1]
        with torch.inference_mode():
            out = self.model.generate(
                input_ids=encoded["input_ids"],
                attention_mask=encoded["attention_mask"],
                pixel_values=pixel_values,
                image_grid_thw=image_grid_thw,
                do_sample=False,
                max_new_tokens=max_new_tokens,
                eos_token_id=stops,
                pad_token_id=tok.pad_token_id,
                use_cache=True,
            )
        gen_ids = out[0, width:].tolist()
        for i, tid in enumerate(gen_ids):
            if tid in stops:
                gen_ids = gen_ids[:i]
                break
        text = tok.decode(gen_ids, skip_special_tokens=True).strip()
        return {
            "text": text,
            "input_tokens": int(width),
            "visual_tokens": found_visual,
            "image_count": len(images),
            "output_tokens": len(gen_ids),
            "seconds": round(time.perf_counter() - t0, 2),
            "load_seconds": self.load_seconds,
            "peak_gib": round(peak_bytes() / (1024 ** 3), 2),
            "params": self.param_count,
            "device": "CPU (no CUDA)",
            "mentor_tip": mentor_tip.strip(),
            "model_arm": model_arm,
            "episode_history_steps": episode_history.count("\n") + 1 if episode_history else 0,
            "prior_image_count": len(images) - 1,
        }
