"""TopK SAE egitimi ve metrikler."""
from __future__ import annotations

import time

import numpy as np


def train_sae(acts, dict_size=2048, k=24, lr=1e-3, epochs=8, batch_size=512,
              seed=0, log_every=100):
    """Aktivasyon matrisi uzerinde TopK SAE egitir.

    Donen: (sae, metrics, history)
    """
    import torch
    from .sae import TopKSAE

    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)

    x = torch.from_numpy(np.asarray(acts, dtype="float32"))
    n, d = x.shape
    sae = TopKSAE(d_model=d, dict_size=dict_size, k=k)
    opt = torch.optim.Adam(sae.parameters(), lr=lr)

    history, step, t0 = [], 0, time.time()
    for epoch in range(epochs):
        order = rng.permutation(n)
        epoch_loss, batches = 0.0, 0
        for start in range(0, n, batch_size):
            batch = x[order[start:start + batch_size]]
            recon, _ = sae(batch)
            loss = torch.nn.functional.mse_loss(recon, batch)
            opt.zero_grad()
            loss.backward()
            opt.step()
            sae.normalize_decoder()
            epoch_loss += float(loss.detach())
            batches += 1
            step += 1
            if log_every and step % log_every == 0:
                history.append({"step": step, "loss": epoch_loss / batches})
        history.append({"epoch": epoch + 1, "loss": epoch_loss / max(1, batches)})

    with torch.no_grad():
        sample = x[:min(len(x), 20000)]
        recon, acts_sparse = sae(sample)
        mse = float(torch.nn.functional.mse_loss(recon, sample))
        var = float(sample.var(dim=0).sum())
        resid = float((sample - recon).var(dim=0).sum())
        explained = 1.0 - resid / max(var, 1e-9)
        active = (acts_sparse > 0).float()
        usage = active.mean(dim=0)
        metrics = {
            "mse": mse,
            "explained_variance": explained,
            "l0": float(active.sum(dim=1).mean()),
            "dead_features": int((usage == 0).sum()),
            "dead_ratio": float((usage == 0).float().mean()),
            "dict_size": dict_size,
            "k": k,
            "train_tokens": int(n),
            "seconds": round(time.time() - t0, 1),
        }
    return sae, metrics, history