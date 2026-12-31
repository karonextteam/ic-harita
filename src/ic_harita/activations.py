"""Bir katmandan (residual stream) token aktivasyonlari toplar."""
from __future__ import annotations

import numpy as np

from .model import num_layers as model_num_layers


def resolve_layer(layer: int, n_layers: int) -> int:
    """Negatif indeksi pozitife cevirir. 0 = gomme cikisi, n_layers = son katman."""
    total = n_layers + 1  # hidden_states uzunlugu
    idx = layer + total if layer < 0 else layer
    if not 0 <= idx < total:
        raise ValueError("katman araligi disinda: %s" % layer)
    return idx


def collect_activations(model, tokenizer, texts, layer=-2, max_tokens=60000,
                        batch_size=16, max_length=48):
    """Token aktivasyonlarini toplar.

    Donen: (acts, tokens, owners, layer_index)
      acts   : np.ndarray (N, d) float32
      tokens : list[str]  her satirin token metni (atlas icin)
      owners : list[int]  hangi cumleden geldigi (texts indeksi)
    """
    import torch

    idx = resolve_layer(layer, model_num_layers(model))
    acts, tokens, owners = [], [], []
    total = 0
    with torch.no_grad():
        for start in range(0, len(texts), batch_size):
            batch = texts[start:start + batch_size]
            enc = tokenizer(batch, return_tensors="pt", padding=True,
                            truncation=True, max_length=max_length)
            out = model(**enc, output_hidden_states=True)
            hidden = out.hidden_states[idx]
            mask = enc["attention_mask"].bool()
            for b in range(len(batch)):
                keep = mask[b]
                acts.append(hidden[b][keep].cpu().numpy().astype("float32"))
                ids = enc["input_ids"][b][keep].tolist()
                tokens.extend(tokenizer.convert_ids_to_tokens(ids))
                owners.extend([start + b] * len(ids))
                total += int(keep.sum())
            if total >= max_tokens:
                break
    matrix = np.concatenate(acts, axis=0)[:max_tokens]
    return matrix, tokens[:max_tokens], owners[:max_tokens], idx