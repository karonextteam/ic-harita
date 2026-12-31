"""Eski (zip'siz) pytorch_model.bin dosyasini yeni formata cevirir.

Torch 2.6+ varsayilan olarak weights_only=True kullanir; eski formatli
checkpoint'ler bu modda yuklenemez. Bu script guvenilir bir yerel dosyayi
weights_only=False ile okuyup yeniden kaydeder.
"""
import os
import sys

import torch

path = sys.argv[1] if len(sys.argv) > 1 else "models/distilbert-tr/pytorch_model.bin"
state = torch.load(path, map_location="cpu", weights_only=False)
torch.save(state, path + ".new")
os.replace(path + ".new", path)
print("RESAVED", len(state))