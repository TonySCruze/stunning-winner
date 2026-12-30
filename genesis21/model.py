"""Multimodal Qwen3.5-0.8B loader with matched text-MLP LoRA and frozen ViT."""
from pathlib import Path
from evoroom.vision import build_user_text, preprocess_image_sequence, preprocess_pil, SYSTEM_PROMPT

SEED = 4021
RANK, ALPHA, DROPOUT, LR = 8, 16, 0.05, 1e-4
MODEL_DIR = Path("models/Qwen3.5-0.8B")
BASE = Path("runs/GENESIS-15/candidate-2.pt")
MLP = Path("runs/GENESIS-06/epoch3.pt")
SHA = "b1d30f24164e92e58e6f22b76267d9c5061eca8b86c5cc7e443f80461df2d72d"

ARMS = ("08-fresh-stock", "08-fresh-trained", "08-lineage-base", "08-lineage-trained")
TRAIN = ("08-fresh-trained", "08-lineage-trained")


def attach(model):
    import torch
    from torch import nn

    class LowRank(nn.Module):
        def __init__(self, base):
            super().__init__()
            self.base = base
            self.a = nn.Parameter(torch.empty(RANK, base.in_features, dtype=torch.float32))
            self.b = nn.Parameter(torch.zeros(base.out_features, RANK, dtype=torch.float32))
            nn.init.kaiming_uniform_(self.a, a=5 ** 0.5)
            self.drop = nn.Dropout(DROPOUT)
            self.scale = ALPHA / RANK

        def forward(self, x):
            return self.base(x) + (self.drop(x) @ self.a.T @ self.b.T) * self.scale

    n = 0
    for layer in model.model.language_model.layers:
        for name in ("gate_proj", "up_proj", "down_proj"):
            setattr(layer.mlp, name, LowRank(getattr(layer.mlp, name)))
            n += 1
    assert n == 72
    return n


def adapter(model):
    return {n: p for n, p in model.named_parameters() if p.requires_grad}


def state(model):
    return {n: p.detach().cpu().clone() for n, p in adapter(model).items()}


def resolve_device(device: str = "cpu"):
    import torch

    try:
        selected = torch.device(device)
    except (TypeError, RuntimeError) as exc:
        raise ValueError(f"Invalid EvoMind device: {device}") from exc
    if selected.type not in ("cpu", "cuda"):
        raise ValueError(f"Unsupported EvoMind device: {selected.type}")
    if selected.type == "cuda":
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA was requested but is unavailable")
        index = selected.index
        if index is None:
            index = torch.cuda.current_device()
        if index < 0 or index >= torch.cuda.device_count():
            raise ValueError(f"CUDA device index is unavailable: {index}")
        selected = torch.device("cuda", index)
    return selected


def device_info(device):
    import torch

    selected = resolve_device(str(device))
    info = dict(
        device=str(selected),
        precision="float32",
        accelerator=None,
        accelerator_memory_bytes=0,
        cuda_version=None,
    )
    if selected.type == "cuda":
        properties = torch.cuda.get_device_properties(selected)
        info.update(
            accelerator=properties.name,
            accelerator_memory_bytes=properties.total_memory,
            cuda_version=torch.version.cuda,
        )
    return info


def runtime_info(model):
    import torch

    device = next(model.parameters()).device
    info = device_info(device)
    info.update(peak_device_allocated_bytes=0, peak_device_reserved_bytes=0)
    if device.type == "cuda":
        torch.cuda.synchronize(device)
        info["peak_device_allocated_bytes"] = torch.cuda.max_memory_allocated(device)
        info["peak_device_reserved_bytes"] = torch.cuda.max_memory_reserved(device)
    return info


def restore(model, weights):
    import torch
    params = adapter(model)
    assert params.keys() == weights.keys(), (len(params), len(weights))
    with torch.no_grad():
        for n, p in params.items():
            p.copy_(weights[n].to(device=p.device, dtype=p.dtype))


def load(arm, checkpoint=None, *, device: str = "cpu"):
    import sys
    sys.path.insert(0, str(Path("runs/qwen-deps").resolve()))
    import torch
    import transformers as hf

    selected_device = resolve_device(device)
    assert hf.__version__ == "5.4.0"
    torch.set_num_threads(3)
    torch.manual_seed(SEED)
    tok = hf.AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
    model = hf.Qwen3_5ForConditionalGeneration.from_pretrained(
        MODEL_DIR, dtype=torch.bfloat16, local_files_only=True
    ).float().eval()
    total = sum(p.numel() for p in model.parameters())
    vision_params = sum(p.numel() for p in model.model.visual.parameters())
    assert total == 852985920
    model.requires_grad_(False)
    lineage = "lineage" in arm
    if lineage:
        model.model.language_model.layers[-1].mlp.load_state_dict(
            torch.load(MLP, weights_only=True, map_location="cpu")
        )
    projections = 0
    if arm != "08-fresh-stock":
        torch.manual_seed(SEED)
        projections = attach(model)
        if lineage:
            raw = torch.load(BASE, weights_only=True, map_location="cpu")["adapter"]
            mapped = {k.replace("model.layers.", "model.language_model.layers."): v for k, v in raw.items()}
            restore(model, mapped)
        if checkpoint:
            restore(model, torch.load(checkpoint, weights_only=True, map_location="cpu")["adapter"])
    model.to(selected_device)
    if selected_device.type == "cuda":
        torch.cuda.synchronize(selected_device)
        torch.cuda.reset_peak_memory_stats(selected_device)
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    size = dict(
        total=total,
        vision=vision_params,
        text=total - vision_params,
        trainable=trainable,
        projections=projections,
    )
    size.update(runtime_info(model))
    return model, tok, size


def build_prompt(
    tok,
    goal_text: str,
    feedback: str,
    holding: str | None,
    visual_tokens: int,
    mentor_tip: str = "",
    system_prompt: str = SYSTEM_PROMPT,
    episode_history: str = "",
    image_count: int = 1,
) -> str:
    user_text = build_user_text(goal_text, feedback, holding, mentor_tip, episode_history)
    if image_count > 1:
        user_text = (
            f"Visual sequence: {image_count} frames in chronological order; "
            "the final frame is the current view.\n" + user_text
        )
    messages = [
        {"role": "system", "content": [{"type": "text", "text": system_prompt}]},
        {
            "role": "user",
            "content": ([{"type": "image"} for _ in range(image_count)]
                        + [{"type": "text", "text": user_text}]),
        },
    ]
    prompt = tok.apply_chat_template(
        messages, enable_thinking=False, add_generation_prompt=True, tokenize=False
    )
    placeholder = "<|image_pad|>"
    if prompt.count(placeholder) == image_count:
        prompt = prompt.replace(placeholder, placeholder * (visual_tokens // image_count))
    elif placeholder in prompt:
        raise ValueError("Chat template did not preserve one image placeholder per frame")
    else:
        image_segments = "".join(
            f"<|vision_start|>{placeholder * (visual_tokens // image_count)}<|vision_end|>\n"
            for _ in range(image_count)
        )
        prompt = prompt.replace(
            user_text,
            f"{image_segments}{user_text}",
            1,
        )
    return prompt


def language_vision(
    model,
    tok,
    img,
    goal_text: str,
    feedback: str,
    holding: str | None,
    answer: str,
    *,
    prior_images: tuple | list = (),
    episode_history: str = "",
    system_prompt: str = SYSTEM_PROMPT,
):
    import torch

    images = [*prior_images, img]
    pixel_values, image_grid_thw, visual_tokens = preprocess_image_sequence(images)
    device = next(model.parameters()).device
    pixel_values = pixel_values.to(device)
    image_grid_thw = image_grid_thw.to(device)
    prompt = build_prompt(
        tok,
        goal_text,
        feedback,
        holding,
        visual_tokens,
        system_prompt=system_prompt,
        episode_history=episode_history,
        image_count=len(images),
    )
    prefix = tok.encode(prompt, add_special_tokens=False)
    ids = tok.encode(prompt + answer + "<|im_end|>", add_special_tokens=False)
    assert ids[:len(prefix)] == prefix and len(ids) > len(prefix)
    x = torch.tensor([ids], dtype=torch.long, device=device)
    mask = torch.ones_like(x)
    img_tok_id = getattr(model.config, "image_token_id", 248056)
    mm_types = (x[:, :-1] == img_tok_id).long()
    out = model.model(
        input_ids=x[:, :-1],
        attention_mask=mask[:, :-1],
        mm_token_type_ids=mm_types,
        pixel_values=pixel_values,
        image_grid_thw=image_grid_thw,
        use_cache=False,
    )
    logits = model.lm_head(out.last_hidden_state[:, len(prefix) - 1:])
    labels = x[:, len(prefix):]
    loss = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.shape[-1]), labels.reshape(-1))
    return loss, len(ids), visual_tokens


def predict_vision(
    model,
    tok,
    img,
    goal_text: str,
    feedback: str,
    holding: str | None,
    max_new_tokens: int = 12,
    mentor_tip: str = "",
    system_prompt: str = SYSTEM_PROMPT,
    episode_history: str = "",
    prior_images: tuple | list = (),
):
    import torch
    from genesis04.study import final

    images = [*prior_images, img]
    pixel_values, image_grid_thw, visual_tokens = preprocess_image_sequence(images)
    device = next(model.parameters()).device
    pixel_values = pixel_values.to(device)
    image_grid_thw = image_grid_thw.to(device)
    prompt = build_prompt(
        tok,
        goal_text,
        feedback,
        holding,
        visual_tokens,
        mentor_tip,
        system_prompt,
        episode_history,
        len(images),
    )
    encoded = tok(prompt, return_tensors="pt", add_special_tokens=False)
    x = {key: value.to(device) for key, value in encoded.items()}
    img_tok_id = getattr(model.config, "image_token_id", 248056)
    assert int((x["input_ids"] == img_tok_id).sum().item()) == visual_tokens
    stops = list(dict.fromkeys([
        tok.eos_token_id,
        tok.convert_tokens_to_ids("<|im_end|>"),
        tok.convert_tokens_to_ids("<|endoftext|>"),
    ]))
    model.eval()
    with torch.inference_mode():
        y = model.generate(
            input_ids=x["input_ids"],
            attention_mask=x["attention_mask"],
            mm_token_type_ids=(x["input_ids"] == img_tok_id).long(),
            pixel_values=pixel_values,
            image_grid_thw=image_grid_thw,
            do_sample=False,
            max_new_tokens=max_new_tokens,
            eos_token_id=stops,
            pad_token_id=tok.pad_token_id,
            use_cache=True,
        )
    ids, ended, n = final(y[0, x["input_ids"].shape[1]:].tolist(), False, None, stops)
    return dict(
        text=tok.decode(ids, skip_special_tokens=True).strip(),
        ended=ended,
        tokens=n,
        inputs=int(x["input_ids"].shape[1]),
        visual_tokens=visual_tokens,
        image_count=len(images),
    )


def release():
    import gc
    gc.collect()
