"""Otomatik rapor (Markdown)."""
from __future__ import annotations


def _table(rows, cols):
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join([":--"] * len(cols)) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(str(row.get(c, "")) for c in cols) + " |")
    return "\n".join(lines)


def build_report(summary, atlas_rows, causal=None, top_n=15):
    model = summary.get("model", {})
    sae = summary.get("sae", {})
    out = []
    out.append("# Ic Harita - Otomatik Deney Raporu")
    out.append("")
    out.append("Bu dosya `py run_all.py` tarafindan uretilir.")
    out.append("")
    out.append("## 1. Model ve katman")
    out.append("")
    out.append(_table([
        {"Alan": "Model", "Deger": model.get("name")},
        {"Alan": "Gizli boyut (d_model)", "Deger": model.get("hidden_size")},
        {"Alan": "Katman sayisi", "Deger": model.get("num_layers")},
        {"Alan": "Aktivasyon katmani (index)", "Deger": summary.get("layer_index")},
        {"Alan": "Toplanan token", "Deger": summary.get("n_activations")},
    ], ["Alan", "Deger"]))
    out.append("")
    out.append("## 2. SAE egitimi")
    out.append("")
    if sae:
        out.append(_table([
            {"Metrik": "Aciklanan varyans", "Deger": round(sae.get("explained_variance", 0), 4)},
            {"Metrik": "MSE", "Deger": round(sae.get("mse", 0), 6)},
            {"Metrik": "L0 (token basina aktif ozellik)", "Deger": round(sae.get("l0", 0), 2)},
            {"Metrik": "Olu ozellik", "Deger": "%d / %d" % (sae.get("dead_features", 0), sae.get("dict_size", 0))},
            {"Metrik": "Egitim token", "Deger": sae.get("train_tokens")},
            {"Metrik": "Sure (sn)", "Deger": sae.get("seconds")},
        ], ["Metrik", "Deger"]))
    else:
        out.append("_SAE egitimi henuz yapilmadi._")
    out.append("")
    out.append("## 3. Ozellik atlasi (en cok kullanilan %d ozellik)" % top_n)
    out.append("")
    top = sorted(atlas_rows, key=lambda r: r.get("usage", 0), reverse=True)[:top_n]
    out.append(_table([
        {"Ozellik": "f%04d" % r["feature"], "Kullanim": "%.4f" % r["usage"],
         "Etiket": r.get("auto_label"), "Olgu": r.get("phenomenon_label", ""),
         "Tetikleyiciler": ", ".join(r.get("top_tokens", [])[:5])}
        for r in top
    ], ["Ozellik", "Kullanim", "Etiket", "Olgu", "Tetikleyiciler"]))
    out.append("")
    if causal:
        out.append("## 4. Nedensel testler (ablasyon / yonlendirme)")
        out.append("")
        out.append("Temel MLM kaybi: " + ", ".join(
            "%s=%.4f" % (k, v) for k, v in sorted(causal.get("base_loss", {}).items())))
        out.append("")
        by_feature = {r["feature"]: r for r in atlas_rows}
        phen = []
        rows = []
        for row in causal.get("features", []):
            meta = by_feature.get(row["feature"], {})
            row["phenomenon_label"] = meta.get("phenomenon_label", "")
            if not phen:
                phen = [k.replace("ablate_", "") for k in row if k.startswith("ablate_")]
            item = {"Ozellik": "f%04d" % row["feature"],
                    "Atlas etiketi": row.get("atlas_label"),
                    "Olgu etiketi": row["phenomenon_label"],
                    "Nedensel etiket": row.get("causal_label"),
                    "Ozgulluk": "%.4f" % row.get("specialization", 0)}
            for p in phen:
                item[p] = "%.4f" % row.get("ablate_" + p, 0)
            rows.append(item)
        out.append(_table(rows, ["Ozellik", "Atlas etiketi", "Olgu etiketi", "Nedensel etiket",
                                 "Ozgulluk"] + phen))
        out.append("")
        agree = sum(1 for r in causal.get("features", [])
                    if r.get("causal_label") and r["causal_label"] == r.get("phenomenon_label"))
        out.append("Cumle-duzeyi olgu etiketi ile nedensel etiket ortusen ozellik: %d / %d"
                   % (agree, len(causal.get("features", []))))
    else:
        out.append("## 4. Nedensel testler")
        out.append("")
        out.append("_Nedensel testler henuz yapilmadi._")
    out.append("")
    return "\n".join(out)