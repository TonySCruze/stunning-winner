"""Greedy prefix masks over the unchanged tokenizer. No question access."""
from time import monotonic
from .actions import LABELS, OPERATIONS


class Grammar:
    def __init__(self, tokenizer):
        self.tok = tokenizer
        self.eos = tokenizer.eos_token_id
        encode = lambda s: tokenizer.encode(s, add_special_tokens=False)
        self.symbols = {s: encode(s)[0] for s in " -0123456789"}
        assert all(encode(s) == [i] for s,i in self.symbols.items())
        self.digits = [self.symbols[str(n)] for n in range(10)]
        self.modes = {}
        for mode in ("full","args","label","answer"):
            options = []
            if mode == "label":
                options = [(encode(s), "end") for s in LABELS]
            if mode in ("full","answer"):
                options = [(encode(s), "text") for s in LABELS if
                           s == "ANSWER" or s == "ASK" and mode == "full"]
            if mode in ("full","args"):
                prefix = "CALCULATE " if mode == "full" else ""
                options.extend((encode(prefix + op + " "), "number") for op in OPERATIONS)
            self.modes[mode] = options
        self.content, self.start, self.leading = [], [], []
        for token in range(len(tokenizer)):
            if token in tokenizer.all_special_ids:
                continue
            s = tokenizer.decode([token])
            if s.strip() and "\n" not in s and "\r" not in s:
                self.content.append(token)
                if s.startswith(" "):
                    self.leading.append(token)
                else:
                    self.start.append(token)
        self.more = self.content + [self.eos]
        self.first = self.leading + [self.symbols[" "]]

    def allowed(self, mode, ids):
        choices = []
        for prefix, kind in self.modes[mode]:
            if len(ids) < len(prefix):
                if prefix[:len(ids)] == ids:
                    choices.append(prefix[len(ids)])
                continue
            if ids[:len(prefix)] != prefix:
                continue
            rest = ids[len(prefix):]
            if kind == "end":
                return [self.eos]
            if kind == "text":
                if not rest:
                    return self.first
                return self.start if rest == [self.symbols[" "]] else self.more
            nums = self.tok.decode(rest).split(" ")
            digits = nums[-1].lstrip("-")
            if not digits:
                return self.digits + ([] if nums[-1] else [self.symbols["-"]])
            stop = self.eos if len(nums) == 2 else self.symbols[" "]
            return [stop] + (self.digits if len(digits)<4 and digits!="0" else [])
        if not choices:
            raise ValueError("Unreachable grammar prefix")
        return list(set(choices))


def generator(backend, grammar):
    import torch
    tok = backend.tokenizer
    backend.model.eval()
    def generate(prompt, mode):
        start = monotonic()
        x = tok.apply_chat_template([dict(role="user",content=prompt)],
                                    add_generation_prompt=True, return_tensors="pt")
        n = x.numel()
        if n > 512:
            raise ValueError("Input exceeds study budget")
        def mask(batch, ids):
            return grammar.allowed(mode, ids[n:].tolist())
        with torch.inference_mode():
            ids = backend.model.generate(input_ids=x, attention_mask=torch.ones_like(x),
                max_new_tokens=24, do_sample=False,
                prefix_allowed_tokens_fn=None if mode=="free" else mask)[0,n:].tolist()
        return dict(text=tok.decode(ids, skip_special_tokens=True), ids=ids,
                    capped=ids[-1]!=grammar.eos, input_tokens=n, generated_tokens=len(ids),
                    seconds=monotonic()-start)
    return generate
