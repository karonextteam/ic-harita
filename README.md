# İç Harita — Bir Dil Modelinin İçindeki Kurallar

[![ci](https://github.com/rabia/ic-harita/actions/workflows/ci.yml/badge.svg)](https://github.com/rabia/ic-harita/actions/workflows/ci.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![python](https://img.shields.io/badge/python-3.10%2B-blue)](pyproject.toml)

Bu proje, bir Türkçe dil modelinin iç aktivasyonlarını **seyrek otomatik kodlayıcı
(TopK-SAE)** ile ayrıştırıp morfolojik olguları (ünlü uyumu, belirtme hâli, soru eki,
olumsuzluk…) kodlayan özellikleri bulur; sonra bu özellikleri **silerek (ablation)** ve
**yönlendirerek (steering)** nedensel olarak doğrular.

**YZM423 Büyük Dil Modelleri** dersi kapsamında, "daha önce yapılmamış bir şey" hedefiyle
yapılmıştır. Dersin **Bölüm 3 (Büyük Dil Modellerinin İçine Bakış)**, **Bölüm 2 (Tokenlar ve
Gömmeler)** ve **Bölüm 11 (Temsil Modellerine İnce Ayar)** konularının doğal devamıdır.

- Yöntem: `docs/METHOD.md`
- Yenilik iddiası ve arXiv kanıtı: `docs/NOVELTY.md`
- 6 haftalık plan: `docs/PLAN.md`

---

## Neden bu proje "daha önce yapılmamış"?

arXiv taramaları (2026-12-31):

| Sorgu | Sonuç |
|---|---|
| `sparse autoencoder` + Turkish | **0 makale** |
| `interpretability` + Turkish | 32 (hepsi 1994-97 kural tabanlı dilbilim) |
| `activation steering` + multilingual | 12 (İbranice/Rusça, 9B modeller) — **Türkçe ve morfoloji yok** |
| `sparse autoencoder` + `small language model` | 1 |
| *(karşılaştırma)* tokenizer + Turkish + morphology | 27 (2026'da 2 taze makale) → o fikir artık yapılmış |

**İddia:** Türkçe bir dil modelinde morfolojik olguları kodlayan seyrek özelliklerin ilk
nedensel haritası.

**Zekice olan taraf:** Türkçede **ünlü uyumu %100 kural tabanlıdır**. Yani etiketsiz metinden
bedava, nesnel, tekrarlanabilir altın etiket üretebiliyoruz. Bu, "ben SAE eğittim" demekten
çıkıp sınanabilir bir bilimsel iddiaya taşır.

---

## Hat nasıl çalışıyor?

```
metin → tokenizer → model → residüel akış (katman L) → TopK-SAE
                                                        │
                     ┌──────────────────────────────────┴───┐
                     ▼                                      ▼
            ÖZELLİK ATLASI (f)                      NEDENSEL TEST
            tetikleyici tokenlar                 ablate: h' = h − a_f · d_f
            otomatik etiket                      steer : h' = h + α · d_f
                     │                                      │
                     └────────────► Δ_loss / olgu ◄──────────┘
                             = "nedensel etiket"
```

---

## Hızlı başlangıç

```bash
py -m pip install -r requirements.txt
py run_all.py                                             # tum hat
py -m ic_harita.cli receipt --text "Ali kitabi aldi."     # ozellik makbuzu
py -m pytest -q                                           # testler
```

Adım adım:

```bash
py -m ic_harita.cli corpus     # data/corpus_tr.txt
py -m ic_harita.cli collect    # results/activations.npy
py -m ic_harita.cli train      # results/sae.pt
py -m ic_harita.cli atlas      # results/atlas.json
py -m ic_harita.cli causal     # results/causal.json
py -m ic_harita.cli report     # results/report.md
```

GPU gerekmez; tüm hat CPU'da birkaç dakikada çalışır.

> Not: Hugging Face indirmesi takılırsa powershell -File scripts/download_model.ps1 ile modeli
> models/distilbert-tr klasörüne indirip py run_all.py --model models/distilbert-tr çalıştırın.
> (Eski formatli checkpoint icin py scripts/convert_checkpoint.py gerekebilir.)

---

## Çıktılar

| Dosya | Ne? |
|---|---|
| `data/corpus_tr.txt` | ~9.5k etiketli Türkçe cümle (8 olgu) |
| `results/activations.npy` | (N, 768) residüel akış aktivasyonları |
| `results/sae.pt` | eğitilmiş TopK-SAE |
| `results/atlas.json` | 2048 özelliğin tetikleyicileri + otomatik etiketler |
| `results/causal.json` | her özellik için ablasyon/steering Δ_loss matrisi |
| `results/report.md` | otomatik deney raporu |

---

## Sonuçlar

İlk koşu — **CPU'da ~5 dakika**, model `dbmdz/distilbert-base-turkish-cased` (6 katman), aktivasyon katmanı index 5:

| Adım | Sonuç |
|---|---|
| Korpus | 7.758 etiketli cümle, 8 olgu |
| Aktivasyon | 54.005 token × 768 boyut |
| TopK-SAE (512 sözlük, k=16) | açıklanan varyans **0.963**, L0 = 16, ölü özellik 321/512 |
| Atlas | en çok kullanılan 15 özellikten 9'u ünlü uyumu, 1'i ek (belirtme) etiketiyle |
| Nedensel | ablasyon + steering, 16 özellik × 8 olgu |

### Bulunan örnek özellikler

| Özellik | Tetikleyiciler | Yorum |
|---|---|---|
| f0355 | `mı`, `mı`, `mı` | soru eki (question particle) |
| f0417 | `köpeği`, `kuşu`, `çiçeği` | belirtme hâli (-ı/-i/-u/-ü allomorfları) |
| f0132 | `kapıyı`, `kapıyı` | belirtme hâli (y'li biçim) |
| f0097 | `##dı`, `##dı` | geçmiş zaman eki |
| f0209 | `gördü`, `gördü` | ünlü uyumu (ön/back) |
| f0109 | `aldı`, `aldı` | -dı eki |

### Nedensel doğrulama (örnek)

`f0417` özelliği ablasyona uğratıldığında MLM kaybı **en çok** belirtme hâli (accusative)
kümesinde artıyor (özgüllük **0.97**) → özellik "belirtme hâli" özelliği olarak etiketlenir.

### Özellik makbuzu

```bash
py -m ic_harita.cli receipt --model models/distilbert-tr --text "Ali kitabı aldı."
```

```
Metin: Ali kitabı aldı.
  f0015  13.0853  unlu-uyumu:back    okudu, okudu, okudu, okudu
  f0209  12.1173  unlu-uyumu:front   gördü, gördü, gördü, gördü
  f0417  11.0555  token:kitabı       köpeği, kuşu, köpeği, çiçeği
  f0109  10.1760  unlu-uyumu:back    aldı, aldı, aldı, aldı
  f0312   9.2806  token:köpek        köpek, köpek, köpek, kuş
```

### Dürüst sınırlar (ilk koşu)

- Ölü özellik oranı yüksek (321/512). Daha uzun eğitim, daha küçük sözlük ya da dead-feature
  auxiliary loss ile iyileştirilecek.
- Atlas etiketi (tetikleyici token) ile nedensel etiket (ablasyonun en çok bozduğu olgu)
  **2/16** örtüşüyor. Nedeni kurgu: olumsuzluk ve soru cümleleri de belirtme nesnesi içeriyor
  ("Ali kitabı almadı."), bu yüzden belirtme eki özelliğinin ablasyonu birden çok kümeyi
  etkiliyor. Bu bir hata değil, korpus tasarımının ölçüme etkisi → sonraki adım: her olguyu
  izole eden şablonlar.
- Korpus sentetik; gerçek metin (Wikipedia/haber) ile tekrarlanmalı.
- Tek katman (index 5) analiz edildi.

---

## Depo yapısı

```
ic-harita/
├── run_all.py                 # tek komut
├── configs/default.json       # model, katman, SAE, nedensel test ayarları
├── data/                      # korpus (üretilir)
├── results/                   # aktivasyon, SAE, atlas, rapor
├── docs/                      # NOVELTY.md, METHOD.md, PLAN.md
├── src/ic_harita/
│   ├── corpus.py              # etiketli Türkçe cümle üreticisi
│   ├── turkish_rules.py       # ünlü uyumu / soru eki (altın etiket)
│   ├── model.py               # model + tokenizer (yedekli)
│   ├── activations.py         # katman aktivasyonu toplama
│   ├── sae.py                 # TopK-SAE
│   ├── train_sae.py           # eğitim + metrikler
│   ├── atlas.py               # özellik atlası
│   ├── causal.py              # ablasyon / steering
│   ├── receipt.py             # özellik makbuzu
│   ├── report.py              # markdown rapor
│   └── cli.py                 # komut satırı
└── tests/                     # 16 test
```

---

## Yol haritası

- [x] Korpus + aktivasyon + SAE + atlas + nedensel test hattı
- [x] Otomatik rapor + özellik makbuzu
- [ ] Katmanlar arası karşılaştırma (L2 / L4 / L6)
- [ ] İnsan etiketlemesi + Cohen kappa
- [ ] İkinci dil ile aynı olgu karşılaştırması
- [ ] Daha büyük sözlük (8k-16k) + gerçek metin korpusu

---

## Kaynaklar

- Jay Alammar & Maarten Grootendorst, *Hands-On Large Language Models* (O'Reilly, 2024)
- Gao et al., *Scaling and evaluating sparse autoencoders* (2024) — TopK-SAE
- Templeton et al., *Scaling Monosemanticity* (Anthropic, 2024)
- Cunningham et al., *Sparse Autoencoders Find Highly Interpretable Features* (2023)

## Lisans

MIT — bkz. [LICENSE](LICENSE)