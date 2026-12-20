"""Frozen multilingual sentence encoder. Offline inference after hash verification."""

import hashlib
from time import perf_counter

from nr_download import ROOT


class Encoder:
    def __init__(self):
        import torch
        from transformers import AutoModel, PreTrainedTokenizerFast

        torch.set_num_threads(4)
        for file, h in {
            "config.json": "6300193cb75e01cf80c96decef7187dfb33094d97cc1490b7ead6ff134476e4e",
            "model.safetensors": "eaa086f0ffee582aeb45b36e34cdd1fe2d6de2bef61f8a559a1bbc9bd955917b",
            "tokenizer.json": "2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8",
        }.items():
            with (ROOT / file).open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != h:
                    raise ValueError("model drift")
        self.tok = PreTrainedTokenizerFast(
            tokenizer_file=str(ROOT / "tokenizer.json"), pad_token="<pad>"
        )
        self.model = AutoModel.from_pretrained(
            ROOT, local_files_only=True, use_safetensors=True
        ).eval()
        self.tokens = self.ms = 0
        self.cache = {}

    def encode(self, strings):
        import numpy as np
        import torch

        new = list(dict.fromkeys(x for x in strings if x not in self.cache))
        start = perf_counter()
        for j in range(0, len(new), 32):
            xs = new[j : j + 32]
            batch = self.tok(xs, padding=True, return_tensors="pt")
            mask = batch["attention_mask"].unsqueeze(-1)
            if mask.shape[1] > 128:
                raise ValueError("oversize, no silent truncation")
            self.tokens += int(mask.sum())
            with torch.inference_mode():
                features = self.model(**batch).last_hidden_state
                vectors = torch.nn.functional.normalize(
                    (features * mask).sum(1) / mask.sum(1), dim=1
                )
            self.cache.update(zip(xs, vectors.numpy(), strict=True))
        self.ms += (perf_counter() - start) * 1000
        return np.stack([self.cache[x] for x in strings])
