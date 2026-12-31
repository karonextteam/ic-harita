"""Ozellik atlasi: her SAE ozelligi icin tetikleyici ornekler ve otomatik etiket."""
from __future__ import annotations

import numpy as np

from . import turkish_rules as tr


def feature_stats(acts, sae, batch_size=4096):
    """(usage, max_activation) dondurur."""
    import torch

    d = sae.dict_size
    counts = np.zeros(d, dtype=np.int64)
    maxact = np.zeros(d, dtype=np.float32)
    total = 0
    for start in range(0, len(acts), batch_size):
        chunk = torch.from_numpy(np.asarray(acts[start:start + batch_size], dtype="float32"))
        with torch.no_grad():
            a = sae.encode(chunk).numpy()
        counts += (a > 0).sum(axis=0)
        maxact = np.maximum(maxact, a.max(axis=0))
        total += len(chunk)
    return counts / max(total, 1), maxact


def top_examples_per_feature(acts, sae, k=6, batch_size=4096, min_activation=0.0):
    """Her ozellik icin en yuksek aktivasyonlu k token: {feature: [(act, index)]}"""
    import torch

    d = sae.dict_size
    best = [[] for _ in range(d)]
    for start in range(0, len(acts), batch_size):
        chunk = torch.from_numpy(np.asarray(acts[start:start + batch_size], dtype="float32"))
        with torch.no_grad():
            a = sae.encode(chunk).numpy()
        for f in range(d):
            col = a[:, f]
            if float(col.max()) <= min_activation:
                continue
            cut = min(k, col.shape[0])
            idx = np.argpartition(col, -cut)[-cut:]
            for i in idx:
                if col[i] > 0:
                    best[f].append((float(col[i]), start + int(i)))
    out = {}
    for f, rows in enumerate(best):
        rows.sort(reverse=True)
        out[f] = rows[:k]
    return out


def harmony_purity(tokens):
    """En yuksek aktivasyonlu tokenlarin unlu uyumu safligi."""
    classes = [tr.harmony_class(t) for t in tokens if tr.vowels(t)]
    if not classes:
        return 0.0, "unknown"
    back = sum(1 for c in classes if c == "back")
    major = "back" if back * 2 >= len(classes) else "front"
    return round(max(back, len(classes) - back) / len(classes), 3), major


def build_atlas(acts, tokens, owners, texts, sae, k=6, min_activation=0.0):
    usage, maxact = feature_stats(acts, sae)
    examples = top_examples_per_feature(acts, sae, k=k, min_activation=min_activation)
    rows = []
    for f in range(sae.dict_size):
        picked = examples[f]
        toks = [tokens[i] for _, i in picked]
        ctxs = [texts[owners[i]] for _, i in picked]
        purity, major = harmony_purity(toks)
        if purity >= 0.8 and toks:
            label = "unlu-uyumu:" + major
        else:
            label = "token:" + (toks[0] if toks else "-")
        rows.append({
            "feature": f,
            "usage": float(usage[f]),
            "max_activation": float(maxact[f]),
            "top_tokens": toks,
            "top_texts": ctxs,
            "auto_label": label,
            "harmony_purity": purity,
        })
    return rows