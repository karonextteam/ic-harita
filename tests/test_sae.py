import pytest

torch = pytest.importorskip("torch")

from ic_harita.sae import TopKSAE, load_sae, save_sae


def test_topk_sparsity():
    torch.manual_seed(0)
    sae = TopKSAE(d_model=32, dict_size=64, k=4)
    x = torch.randn(8, 32)
    recon, acts = sae(x)
    assert recon.shape == x.shape
    assert acts.shape == (8, 64)
    assert float((acts > 0).sum(dim=1).float().mean()) <= 4.0


def test_decoder_columns_unit_norm():
    sae = TopKSAE(d_model=16, dict_size=32, k=3)
    norms = sae.W_dec.norm(dim=0)
    assert torch.allclose(norms, torch.ones_like(norms), atol=1e-4)


def test_save_load_roundtrip(tmp_path):
    torch.manual_seed(0)
    sae = TopKSAE(d_model=16, dict_size=32, k=3)
    path = tmp_path / "sae.pt"
    save_sae(sae, path)
    loaded = load_sae(path)
    assert loaded.dict_size == 32 and loaded.k == 3
    x = torch.randn(4, 16)
    assert torch.allclose(sae.decode(sae.encode(x)), loaded.decode(loaded.encode(x)))