"""Yapilandirma yukleme yardimcilari."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load_config(path=None) -> dict:
    """configs/default.json dosyasini okur ve koke ait yolu ekler."""
    cfg_path = Path(path) if path else ROOT / "configs" / "default.json"
    with cfg_path.open(encoding="utf-8") as handle:
        cfg = json.load(handle)
    cfg["_root"] = str(ROOT)
    return cfg


def results_path(cfg: dict, *parts: str) -> Path:
    out = Path(cfg["_root"]) / "results"
    out.mkdir(parents=True, exist_ok=True)
    return out.joinpath(*parts)