# 6 haftalik yol haritasi

| Hafta | Is | Cikti |
|---|---|---|
| 0 | Literatur + isimlendirme (bu depo, NOVELTY.md) | 2 sayfalik related-work tablosu |
| 1 | Korpus + aktivasyon toplama | `results/activations.npy` |
| 2 | TopK SAE egitimi + dead feature takibi | `results/sae.pt`, `sae_metrics.json` |
| 3 | Ozellik atlasi + otomatik etiketleme | `results/atlas.json`, `report.md` |
| 4 | Nedensel testler: ablasyon + steering + kontrol gruplari | `results/causal.json` |
| 5 | Diller arasi paylasim deneyi + makbuz demosu | README + demo |
| 6 | Rapor + arXiv taslagi + blog | 6-10 sayfa |

## Milestone'lar

- **M1 (hafta 2 sonu):** SAE aciklanan varyans > 0.6 ve olu ozellik orani < 0.2
- **M2 (hafta 3 sonu):** en az 5 ozellik `unlu-uyumu:*` veya anlamli token etiketiyle etiketlenmis
- **M3 (hafta 4 sonu):** en az 1 ozellikte ablasyon ozgulluk > 0 (yani en cok etkiledigi
  olgu belirgin sekilde ayrisiyor) ve atlas etiketi nedensel etiketle ortusuyor
- **M4 (hafta 5 sonu):** ikinci dil (Ingilizce veya baska eklemeli dil) ile ayni olgu
  karsilastirmasi yapilmis

## Riskler ve B plani

| Risk | Olasilik | B plani |
|---|---|---|
| SAE morfolojiye ozel temiz ozellik bulamaz | orta | sozluk boyutunu 8k'ya cikar, k'yi dusur; olmadi prob (lineer sonda) ile devam et |
| Model indirilemez (ag/erisim) | dusuk | `--model bert-base-multilingual-cased` yedegi |
| CPU yavas | dusuk | max_tokens=20000, epochs=4 (config'den) |
| Etiketleme insan dogrulamasi gerekir | yuksek | 100 ozelligi elle etiketle, Cohen kappa raporla |