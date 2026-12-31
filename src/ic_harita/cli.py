"""Komut satiri arayuzu.

Kullanim:
    py -m ic_harita.cli corpus
    py -m ic_harita.cli collect
    py -m ic_harita.cli train
    py -m ic_harita.cli atlas
    py -m ic_harita.cli causal
    py -m ic_harita.cli report
    py -m ic_harita.cli receipt --text "Ali kitabi aldi."
    py -m ic_harita.cli run-all
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import corpus
from .config import load_config, results_path


def _write_json(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def _merge_json(path, update):
    path = Path(path)
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    data.update(update)
    _write_json(path, data)
    return data


def cmd_corpus(cfg, args):
    items = corpus.build_corpus()
    out = Path(cfg["_root"]) / "data" / "corpus_tr.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(i.text for i in items) + "\n", encoding="utf-8")
    print("[corpus] yazildi: %s | cumle: %d" % (out, len(items)))
    print(json.dumps(corpus.stats(), ensure_ascii=False, indent=2))


def do_collect(cfg, args):
    import numpy as np

    from .activations import collect_activations
    from .model import load_model_and_tokenizer, model_info

    model, tokenizer, name = load_model_and_tokenizer(cfg, args.model)
    info = model_info(model, name)
    texts = corpus.corpus_texts()
    acts, tokens, owners, layer_index = collect_activations(
        model, tokenizer, texts,
        layer=cfg["activations"]["layer"],
        max_tokens=cfg["activations"]["max_tokens"],
        batch_size=cfg["activations"]["batch_size"],
        max_length=cfg["activations"]["max_length"],
    )
    np.save(results_path(cfg, "activations.npy"), acts)
    _write_json(results_path(cfg, "tokens.json"),
                {"tokens": tokens, "owners": owners, "texts": texts})
    summary = _merge_json(results_path(cfg, "summary.json"), {
        "model": info,
        "layer_index": int(layer_index),
        "n_activations": int(acts.shape[0]),
        "dim": int(acts.shape[1]),
    })
    print("[collect] %d token, %d boyut, katman index %d" % (acts.shape[0], acts.shape[1], layer_index))
    return model, tokenizer, layer_index, summary


def do_train(cfg, args):
    import numpy as np

    from .sae import save_sae
    from .train_sae import train_sae

    acts = np.load(results_path(cfg, "activations.npy"))
    sae, metrics, history = train_sae(acts, **cfg["sae"])
    save_sae(sae, results_path(cfg, "sae.pt"))
    _write_json(results_path(cfg, "sae_history.json"), history)
    _merge_json(results_path(cfg, "summary.json"), {"sae": metrics})
    print("[train] " + json.dumps(metrics, ensure_ascii=False))
    return sae


def do_atlas(cfg, args):
    import numpy as np

    from .atlas import build_atlas
    from .sae import load_sae

    acts = np.load(results_path(cfg, "activations.npy"))
    blob = json.loads(results_path(cfg, "tokens.json").read_text(encoding="utf-8"))
    sae = load_sae(results_path(cfg, "sae.pt"))
    rows = build_atlas(acts, blob["tokens"], blob["owners"], blob["texts"], sae,
                       k=cfg["atlas"]["top_examples"])
    from collections import Counter

    from .corpus import build_corpus

    phenomenon_of = {item.text: item.phenomenon for item in build_corpus()}
    for row in rows:
        found = [phenomenon_of[t] for t in row.get("top_texts", []) if t in phenomenon_of]
        if found:
            counted = Counter(found)
            row["phenomenon_label"] = counted.most_common(1)[0][0]
            row["phenomenon_purity"] = round(counted.most_common(1)[0][1] / len(found), 3)
        else:
            row["phenomenon_label"] = ""
            row["phenomenon_purity"] = 0.0
    _write_json(results_path(cfg, "atlas.json"), rows)
    top = sorted(rows, key=lambda r: r["usage"], reverse=True)[:10]
    for r in top:
        print("[atlas] f%04d usage=%.4f %-22s %s" % (
            r["feature"], r["usage"], r["auto_label"], ", ".join(r["top_tokens"][:4])))
    return rows


def do_causal(cfg, args, model, tokenizer, layer_index):
    from .causal import evaluate_features
    from .corpus import probe_sets
    from .sae import load_sae

    sae = load_sae(results_path(cfg, "sae.pt"))
    atlas = json.loads(results_path(cfg, "atlas.json").read_text(encoding="utf-8"))
    probes = probe_sets(cfg["causal"]["probes_per_phenomenon"], cfg["causal"]["seed"])
    top = sorted(atlas, key=lambda r: r["usage"], reverse=True)[:cfg["causal"]["top_features"]]
    feats = [r["feature"] for r in top]
    result = evaluate_features(model, tokenizer, sae, layer_index, probes, feats,
                               alpha=cfg["causal"]["alpha"],
                               mask_ratio=cfg["causal"]["mask_ratio"],
                               seed=cfg["causal"]["seed"])
    labels = {r["feature"]: r["auto_label"] for r in atlas}
    for row in result["features"]:
        row["atlas_label"] = labels.get(row["feature"], "?")
    _write_json(results_path(cfg, "causal.json"), result)
    _merge_json(results_path(cfg, "summary.json"), {"causal": {
        "n_features": len(feats), "alpha": cfg["causal"]["alpha"],
        "base_loss": result["base_loss"]}})
    for row in result["features"]:
        print("[causal] f%04d atlas=%-20s causal=%-12s spec=%.4f" % (
            row["feature"], row["atlas_label"], row["causal_label"], row["specialization"]))
    return result


def do_report(cfg, args):
    from .report import build_report

    summary = json.loads(results_path(cfg, "summary.json").read_text(encoding="utf-8"))
    atlas = json.loads(results_path(cfg, "atlas.json").read_text(encoding="utf-8"))
    causal_path = results_path(cfg, "causal.json")
    causal = json.loads(causal_path.read_text(encoding="utf-8")) if causal_path.exists() else None
    out = results_path(cfg, "report.md")
    out.write_text(build_report(summary, atlas, causal), encoding="utf-8")
    print("[report] yazildi: %s" % out)


def cmd_receipt(cfg, args):
    import json as _json

    from .model import load_model_and_tokenizer
    from .receipt import feature_receipt
    from .sae import load_sae

    model, tokenizer, _ = load_model_and_tokenizer(cfg, args.model)
    sae = load_sae(results_path(cfg, "sae.pt"))
    atlas = _json.loads(results_path(cfg, "atlas.json").read_text(encoding="utf-8"))
    summary = _json.loads(results_path(cfg, "summary.json").read_text(encoding="utf-8"))
    rows = feature_receipt(model, tokenizer, sae, atlas, args.text,
                           layer=summary.get("layer_index", -2))
    print("Metin: %s" % args.text)
    for row in rows:
        print("  f%04d  %.4f  %-22s %s" % (
            row["feature"], row["max_activation"], row["auto_label"],
            ", ".join(row["top_tokens"])))


def cmd_run_all(cfg, args):
    cmd_corpus(cfg, args)
    model, tokenizer, layer_index, _ = do_collect(cfg, args)
    do_train(cfg, args)
    do_atlas(cfg, args)
    do_causal(cfg, args, model, tokenizer, layer_index)
    do_report(cfg, args)


def build_parser():
    parser = argparse.ArgumentParser(prog="ic-harita",
                                     description="Ic Harita: modelin icindeki kurallari SAE ile bul")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ["corpus", "collect", "train", "atlas", "causal", "report", "run-all"]:
        sp = sub.add_parser(name)
        sp.add_argument("--config", default=None)
        sp.add_argument("--model", default=None)
    rp = sub.add_parser("receipt")
    rp.add_argument("--config", default=None)
    rp.add_argument("--model", default=None)
    rp.add_argument("--text", required=True)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = load_config(args.config)

    if args.command == "corpus":
        cmd_corpus(cfg, args)
    elif args.command == "collect":
        do_collect(cfg, args)
    elif args.command == "train":
        do_train(cfg, args)
    elif args.command == "atlas":
        do_atlas(cfg, args)
    elif args.command == "causal":
        from .model import load_model_and_tokenizer

        model, tokenizer, _ = load_model_and_tokenizer(cfg, args.model)
        summary = json.loads(results_path(cfg, "summary.json").read_text(encoding="utf-8"))
        do_causal(cfg, args, model, tokenizer, summary["layer_index"])
    elif args.command == "report":
        do_report(cfg, args)
    elif args.command == "receipt":
        cmd_receipt(cfg, args)
    elif args.command == "run-all":
        cmd_run_all(cfg, args)


if __name__ == "__main__":
    main()