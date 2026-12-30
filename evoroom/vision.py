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
MODEL_ARMS = ("stock", "08-fresh-trained", "08-lineage-base", "08-lineage-trained")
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
) -> str:
    text = f"Goal: {goal_text}\nHolding: {holding or 'nothing'}\nLast feedback: {last_feedback}"
    tip = mentor_tip.strip()
    if tip:
        text += f"\nMentor tip: {tip}"
    return text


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
            self.model, self.tokenizer, size = load_arm(model_arm, checkpoint)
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
    ) -> dict:
        import torch
        from genesis11.usage import peak_bytes

        self.load(model_arm)
        tok = self.tokenizer
        t0 = time.perf_counter()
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
            )
            return {
                "text": result["text"],
                "input_tokens": result["inputs"],
                "visual_tokens": result["visual_tokens"],
                "output_tokens": result["tokens"],
                "seconds": round(time.perf_counter() - t0, 2),
                "load_seconds": self.load_seconds,
                "peak_gib": round(peak_bytes() / (1024 ** 3), 2),
                "params": self.param_count,
                "device": "CPU (no CUDA)",
                "mentor_tip": mentor_tip.strip(),
                "model_arm": model_arm,
            }
        pixel_values, image_grid_thw, visual_tokens = preprocess_pil(img)
        user_text = build_user_text(goal_text, last_feedback, holding, mentor_tip)
        messages = [
            {"role": "system", "content": [{"type": "text", "text": system_prompt}]},
            {"role": "user", "content": [{"type": "image"}, {"type": "text", "text": user_text}]},
        ]
        prompt = tok.apply_chat_template(
            messages, enable_thinking=False, add_generation_prompt=True, tokenize=False
        )
        # Expand single <|image_pad|> placeholder to exact merged token count.
        placeholder = "<|image_pad|>"
        if placeholder in prompt:
            prompt = prompt.replace(placeholder, placeholder * visual_tokens, 1)
        else:
            prompt = prompt.replace(
                user_text,
                f"<|vision_start|>{placeholder * visual_tokens}<|vision_end|>\n{user_text}",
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
            "output_tokens": len(gen_ids),
            "seconds": round(time.perf_counter() - t0, 2),
            "load_seconds": self.load_seconds,
            "peak_gib": round(peak_bytes() / (1024 ** 3), 2),
            "params": self.param_count,
            "device": "CPU (no CUDA)",
            "mentor_tip": mentor_tip.strip(),
            "model_arm": model_arm,
        }
