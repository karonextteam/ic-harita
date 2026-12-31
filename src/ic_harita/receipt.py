"""Ozellik makbuzu: bir cumlede hangi ic ozellikler aktif?"""
from __future__ import annotations


def feature_receipt(model, tokenizer, sae, atlas_rows, text, layer=-2, top_n=5,
                    max_length=48):
    """Metni modele verir, en cok aktif olan SAE ozelliklerini ve etiketlerini doner."""
    import torch

    from .activations import resolve_layer
    from .model import num_layers as model_num_layers

    idx = resolve_layer(layer, model_num_layers(model))
    enc = tokenizer([text], return_tensors="pt", truncation=True, max_length=max_length)
    with torch.no_grad():
        out = model(**enc, output_hidden_states=True)
        hidden = out.hidden_states[idx][0]
        acts = sae.encode(hidden).numpy()
    total = acts.max(axis=0)
    order = total.argsort()[::-1][:top_n]
    meta_by_feature = {row["feature"]: row for row in atlas_rows}
    rows = []
    for f in order:
        if float(total[f]) <= 0:
            continue
        meta = meta_by_feature.get(int(f), {})
        rows.append({
            "feature": int(f),
            "max_activation": round(float(total[f]), 4),
            "auto_label": meta.get("auto_label", "?"),
            "top_tokens": meta.get("top_tokens", [])[:4],
        })
    return rows