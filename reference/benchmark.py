"""Bounded CPU training benchmark; no study examples or test data."""
import json
import os
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path('local_deps').resolve()))
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

root = Path('models/SmolLM2-135M')
torch.set_num_threads(2)
model = AutoModelForCausalLM.from_pretrained(root, local_files_only=True, dtype=torch.float32)
tokenizer = AutoTokenizer.from_pretrained(root, local_files_only=True)
model.requires_grad_(False)
layer = model.model.layers[-1]
layer.requires_grad_(True)
optimizer = torch.optim.AdamW(layer.parameters(), lr=1e-5)
inputs = tokenizer('A worker checks the label before choosing a component.', return_tensors='pt')
durations = []
for _ in range(2):
    start = time.perf_counter()
    optimizer.zero_grad(set_to_none=True)
    loss = model(**inputs, labels=inputs['input_ids']).loss
    if not torch.isfinite(loss):
        raise ValueError('Nonfinite benchmark loss')
    loss.backward()
    optimizer.step()
    durations.append(time.perf_counter()-start)
folder = Path('runs/smollm2-benchmark')
folder.mkdir(parents=True, exist_ok=True)
checkpoint = folder/'training-checkpoint.pt'
if checkpoint.exists():
    raise FileExistsError('Preserve the previous benchmark checkpoint')
torch.save({'layer': layer.state_dict(), 'optimizer': optimizer.state_dict()}, checkpoint)
print(json.dumps({'steps': 2, 'seconds': durations, 'tokens_per_step': inputs['input_ids'].numel(),
                  'trainable_parameters': sum(p.numel() for p in layer.parameters()),
                  'checkpoint_bytes': os.path.getsize(checkpoint), 'device': 'cpu'}, indent=2))
