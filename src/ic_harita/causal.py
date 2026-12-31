"""Nedensel testler: ozellik ablasyonu ve yonlendirme.

Iki mudahale turu:
  ablate : h' = h - a_f * d_f    (ozelligin katkisi cikarilir)
  steer  : h' = h + alpha * d_f  (ozellik yonu eklenir)

Etki, her olgu icin ayri *hedefli* MLM kaybi ile olculur: o olgunun tasiyicisi
olan ek token'i maskelenir ve modelin onu dogru tahmin etme kaybindaki degisim
olculur.
"""
from __future__ import annotations

import random


def get_layer_modules(model):
    for path in (("bert", "encoder", "layer"), ("distilbert", "transformer", "layer"),
                 ("roberta", "encoder", "layer"), ("model", "encoder", "layer"),
                 ("model", "layers"), ("transformer", "h")):
        mod = model
        ok = True
        for part in path:
            mod = getattr(mod, part, None)
            if mod is None:
                ok = False
                break
        if ok and hasattr(mod, "__len__"):
            return mod
    raise AttributeError("Katman modulu bulunamadi")


class SAEIntervention:
    """Katman cikisinda SAE ozellikleriyle mudahale eden forward hook."""

    def __init__(self, sae, features, mode="ablate", alpha=0.0):
        self.sae = sae
        self.features = list(features)
        self.mode = mode
        self.alpha = float(alpha)

    def __call__(self, module, inputs, output):
        import torch

        hidden = output[0] if isinstance(output, tuple) else output
        feat_idx = torch.tensor(self.features, dtype=torch.long)
        with torch.no_grad():
            acts = self.sae.encode(hidden)
            directions = self.sae.W_dec.T[feat_idx]
            if self.mode == "ablate":
                new_hidden = hidden - (acts[..., feat_idx] @ directions)
            elif self.mode == "steer":
                new_hidden = hidden + self.alpha * directions.sum(dim=0)
            else:
                new_hidden = hidden
        if isinstance(output, tuple):
            return (new_hidden,) + tuple(output[1:])
        return new_hidden


def build_mlm_batch(tokenizer, items, mask_ratio=0.15, seed=0, max_length=48):
    """Hedefli maskeleme ile MLM girdisi uretir.

    `items` Item listesi (`.text`, `.suffix_word`) ya da duz metin listesi olabilir.
    Item verildiyse o olgunun tasiyicisi olan ekin SON token'i maskelenir; boylece
    kayip dogrudan o olguya odaklanir. Bulunamazsa rastgele maskelemeye duser.
    """
    import torch

    rng = random.Random(seed)
    texts = [getattr(it, "text", it) for it in items]
    enc = tokenizer(texts, return_tensors="pt", padding=True, truncation=True,
                    max_length=max_length, return_offsets_mapping=True)
    offsets = enc["offset_mapping"]
    input_ids = enc["input_ids"].clone()
    labels = torch.full_like(input_ids, -100)
    special = set(tokenizer.all_special_ids)
    targeted = 0

    for b, item in enumerate(items):
        word = getattr(item, "suffix_word", None)
        positions = []
        if word:
            start_char = texts[b].find(word)
            if start_char >= 0:
                end_char = start_char + len(word)
                for i in range(input_ids.shape[1]):
                    o_start, o_end = offsets[b][i]
                    if o_end <= o_start:
                        continue
                    if o_start >= start_char and o_end <= end_char \
                            and int(input_ids[b][i]) not in special:
                        positions.append(i)
        if positions:
            i = positions[-1]
            labels[b][i] = input_ids[b][i]
            input_ids[b][i] = tokenizer.mask_token_id
            targeted += 1
            continue
        candidates = [i for i in range(input_ids.shape[1])
                      if int(enc["attention_mask"][b][i]) == 1
                      and int(input_ids[b][i]) not in special]
        if not candidates:
            continue
        k = max(1, int(round(len(candidates) * mask_ratio)))
        for i in rng.sample(candidates, min(k, len(candidates))):
            labels[b][i] = input_ids[b][i]
            input_ids[b][i] = tokenizer.mask_token_id

    return {"input_ids": input_ids, "attention_mask": enc["attention_mask"],
            "labels": labels, "targeted": targeted}


def masked_lm_loss(model, batch, layer_index, intervention=None):
    import torch

    handle = None
    if intervention is not None:
        layer_module = get_layer_modules(model)[layer_index - 1]
        handle = layer_module.register_forward_hook(intervention)
    try:
        with torch.no_grad():
            out = model(input_ids=batch["input_ids"],
                        attention_mask=batch["attention_mask"],
                        labels=batch["labels"])
        return float(out.loss)
    finally:
        if handle is not None:
            handle.remove()


def evaluate_features(model, tokenizer, sae, layer_index, probes, features, alpha=4.0,
                      mask_ratio=0.15, seed=0):
    """Secili ozellikler icin ablasyon ve yonlendirme etkisini olcer.

    En cok etkilenen olgu ozelligin *nedensel etiketi* olur; `specialization`
    = (max Delta) - (ortalama Delta) ozelligin ne kadar secici oldugunu gosterir.
    """
    batches = {phen: build_mlm_batch(tokenizer, items, mask_ratio, seed)
               for phen, items in probes.items()}
    base = {phen: masked_lm_loss(model, batch, layer_index)
            for phen, batch in batches.items()}
    rows = []
    for f in features:
        row = {"feature": int(f)}
        for phen, batch in batches.items():
            ablated = masked_lm_loss(model, batch, layer_index,
                                     SAEIntervention(sae, [f], "ablate"))
            steered = masked_lm_loss(model, batch, layer_index,
                                     SAEIntervention(sae, [f], "steer", alpha))
            row["ablate_" + phen] = round(ablated - base[phen], 6)
            row["steer_" + phen] = round(steered - base[phen], 6)
        keys = [k for k in row if k.startswith("ablate_")]
        best = max(keys, key=lambda k: row[k])
        row["causal_label"] = best.replace("ablate_", "")
        vals = [row[k] for k in keys]
        row["specialization"] = round(max(vals) - sum(vals) / len(vals), 6)
        rows.append(row)
    return {"base_loss": {k: round(v, 6) for k, v in base.items()}, "features": rows}