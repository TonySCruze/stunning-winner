"""Verify an independently constructed SmolLM2 model against its local reference."""
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path('local_deps').resolve()))
import torch
from safetensors.torch import load_file, save_file
from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer

ROOT = Path('models/SmolLM2-135M-Instruct')
EXPECTED = '5af571cbf074e6d21a03528d2330792e532ca608f24ac70a143f6b369968ab8c'
PROMPTS = ('The door is', 'A person learns a new task by', 'Two plus three equals')


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    weights = ROOT / 'model.safetensors'
    if digest(weights) != EXPECTED:
        raise ValueError('Reference checkpoint hash mismatch')
    tokenizer = AutoTokenizer.from_pretrained(ROOT, local_files_only=True)
    inputs = [tokenizer(p, return_tensors='pt') for p in PROMPTS]
    original = AutoModelForCausalLM.from_pretrained(ROOT, local_files_only=True, dtype=torch.float32).cpu().eval()
    with torch.inference_mode():
        expected = [original(**x).logits.detach().clone() for x in inputs]
    count = sum(p.numel() for p in original.parameters())
    del original
    archive = Path('runs/smollm2-instruct-reference/frozen-logits.safetensors')
    archive.parent.mkdir(parents=True, exist_ok=True)
    tensors = {str(i): value.contiguous() for i, value in enumerate(expected)}
    if archive.exists():
        stored = load_file(str(archive))
        if set(stored) != set(tensors) or any(not torch.equal(stored[k], v) for k, v in tensors.items()):
            raise ValueError('Existing frozen logits differ')
    else:
        save_file(tensors, str(archive))
    frozen = load_file(str(archive))
    config = AutoConfig.from_pretrained(ROOT, local_files_only=True)
    replica = AutoModelForCausalLM.from_config(config, dtype=torch.float32).cpu().eval()
    state = load_file(str(weights), device='cpu')
    missing, unexpected = replica.load_state_dict(state, strict=False)
    # Tied input/output embeddings share storage; safetensors omits the alias.
    if set(missing) - {'lm_head.weight'} or unexpected:
        raise ValueError(f'Incompatible state: missing={missing}, unexpected={unexpected}')
    replica.tie_weights()
    with torch.inference_mode():
        actual = [replica(**x).logits for x in inputs]
    expected = [frozen[str(i)] for i in range(len(PROMPTS))]
    errors = [float((a - b).abs().max()) for a, b in zip(actual, expected, strict=True)]
    if any(not torch.allclose(a, b, rtol=1e-5, atol=1e-5) for a, b in zip(actual, expected, strict=True)):
        raise ValueError(f'Logits differ: {errors}')
    result = dict(model='HuggingFaceTB/SmolLM2-135M-Instruct',
                  revision='12fd25f77366fa6b3b4b768ec3050bf629380bac',
                  weights_sha256=EXPECTED, frozen_logits_sha256=digest(archive), parameters=count, prompts=list(PROMPTS),
                  token_ids=[x['input_ids'].tolist()[0] for x in inputs],
                  max_absolute_logit_error=errors, atol=1e-5, rtol=1e-5,
                  torch=torch.__version__, device='cpu')
    target = Path('runs/smollm2-instruct-reference/verification.json')
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        prior = json.loads(target.read_text())
        if any(prior.get(k) != v for k, v in result.items() if k != 'frozen_logits_sha256'):
            raise ValueError('Existing verification record differs')
    target.write_text(json.dumps(result, indent=2), encoding='utf8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
