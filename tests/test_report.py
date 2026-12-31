from ic_harita.report import build_report


def test_report_contains_sections():
    summary = {
        "model": {"name": "m", "hidden_size": 8, "num_layers": 2},
        "layer_index": 2,
        "n_activations": 10,
        "sae": {"explained_variance": 0.5, "mse": 0.1, "l0": 3.0,
                "dead_features": 1, "dict_size": 8, "train_tokens": 10, "seconds": 1},
    }
    atlas = [{"feature": 0, "usage": 0.5, "auto_label": "unlu-uyumu:back",
              "harmony_purity": 1.0, "top_tokens": ["la", "lar"]}]
    text = build_report(summary, atlas, None)
    assert "Model ve katman" in text
    assert "SAE egitimi" in text
    assert "f0000" in text