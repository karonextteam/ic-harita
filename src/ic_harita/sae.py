"""TopK seyrek otomatik kodlayici (TopK SAE).

Referans: Gao ve ark., "Scaling and evaluating sparse autoencoders" (2024).
"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class TopKSAE(nn.Module):
    def __init__(self, d_model: int, dict_size: int, k: int = 24):
        super().__init__()
        self.d_model = int(d_model)
        self.dict_size = int(dict_size)
        self.k = int(k)
        self.W_enc = nn.Parameter(torch.empty(self.dict_size, self.d_model))
        self.b_enc = nn.Parameter(torch.zeros(self.dict_size))
        self.W_dec = nn.Parameter(torch.empty(self.d_model, self.dict_size))
        self.b_dec = nn.Parameter(torch.zeros(self.d_model))
        nn.init.kaiming_uniform_(self.W_enc)
        with torch.no_grad():
            self.W_dec.copy_(self.W_enc.T)
            self.normalize_decoder()

    @torch.no_grad()
    def normalize_decoder(self) -> None:
        norm = self.W_dec.norm(dim=0, keepdim=True).clamp_min(1e-6)
        self.W_dec.div_(norm)

    def encode(self, x: torch.Tensor) -> torch.Tensor:
        pre = (x - self.b_dec) @ self.W_enc.T + self.b_enc
        vals, idx = torch.topk(pre, self.k, dim=-1)
        acts = torch.zeros_like(pre)
        acts.scatter_(-1, idx, F.relu(vals))
        return acts

    def decode(self, acts: torch.Tensor) -> torch.Tensor:
        return acts @ self.W_dec.T + self.b_dec

    def forward(self, x: torch.Tensor):
        acts = self.encode(x)
        return self.decode(acts), acts

    @property
    def features(self) -> torch.Tensor:
        """Sozluk yonleri: (dict_size, d_model)."""
        return self.W_dec.T

    def meta(self) -> dict:
        return {"d_model": self.d_model, "dict_size": self.dict_size, "k": self.k}


def save_sae(sae: TopKSAE, path) -> None:
    torch.save({"meta": sae.meta(), "state_dict": sae.state_dict()}, str(path))


def load_sae(path) -> TopKSAE:
    blob = torch.load(str(path), map_location="cpu", weights_only=True)
    sae = TopKSAE(**blob["meta"])
    sae.load_state_dict(blob["state_dict"])
    sae.eval()
    return sae