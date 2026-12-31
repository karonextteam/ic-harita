"""Model ve tokenizer yukleme (yedekli)."""
from __future__ import annotations

import logging

LOGGER = logging.getLogger(__name__)


def load_model_and_tokenizer(cfg, model_name=None):
    """Sirayla baslangic + yedek modelleri dener; (model, tokenizer, isim) doner."""
    from transformers import AutoModelForMaskedLM, AutoTokenizer

    names = [model_name] if model_name else [cfg["model"]["primary"], *cfg["model"]["fallbacks"]]
    errors = []
    for name in names:
        try:
            tokenizer = AutoTokenizer.from_pretrained(name)
            model = AutoModelForMaskedLM.from_pretrained(name)
            model.eval()
            LOGGER.info("Model yuklendi: %s", name)
            return model, tokenizer, name
        except Exception as exc:  # ag hatasi, eksik dosya vb.
            LOGGER.warning("Model yuklenemedi (%s): %s", name, exc)
            errors.append("%s -> %s" % (name, exc))
    raise RuntimeError("Hicbir model yuklenemedi:\n" + "\n".join(errors))


def num_layers(model) -> int:
    config = model.config
    for attr in ("num_hidden_layers", "n_layers", "num_layers"):
        if hasattr(config, attr):
            return int(getattr(config, attr))
    raise AttributeError("Katman sayisi bulunamadi")


def hidden_size(model) -> int:
    config = model.config
    for attr in ("hidden_size", "dim", "d_model", "n_embd"):
        if hasattr(config, attr):
            return int(getattr(config, attr))
    raise AttributeError("Gizli boyut bulunamadi")


def model_info(model, name: str) -> dict:
    return {
        "name": name,
        "hidden_size": hidden_size(model),
        "num_layers": num_layers(model),
        "vocab_size": getattr(model.config, "vocab_size", None),
    }