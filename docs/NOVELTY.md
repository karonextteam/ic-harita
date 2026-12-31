# Yenilik iddiasi ve literatur kaniti

> Tarama tarihi: 2026-12-31, kaynak: arXiv API (`http://export.arxiv.org/api/query`).
> Amac: "daha once yapilmamis" iddiasini bos laf olmaktan cikarmak.

## Taradigim sorular ve sonuclar

| Sorgu | Sonuc sayisi | Ne bulundu | Yorum |
|---|---|---|---|
| `all:"sparse autoencoder" AND all:Turkish` | **0** | - | **BOMBOS** |
| `all:interpretability AND all:Turkish` | 32 | 1994-97 kural tabanli dilbilim isleri, 1 tane 2025 fonosemantik ikoniklik calismasi | LLM yorumlanabilirligi YOK |
| `all:"activation steering" AND all:multilingual` | 12 | CLAS (INLG 2026), Target-Language Generation (EMNLP 2026), Cross-Lingual Steering for Figurative Language, Gemma-2-9B SAE + Ibranice/Rusca register | Turkce yok, **morfo-sozdizimi yok** |
| `all:"sparse autoencoder" AND all:"small language model"` | 1 | Geometry of Confabulation and Refusal (Qwen3-1.7B, Gemma 2 2B, Llama 3.2 3B) | kucuk model + SAE az ama var; Turkce yok |
| `all:"sparse autoencoder" AND all:Pythia` | 35 | Pythia-70M'e kadar inilmis | Ingilizce tarafi dolu |
| `all:"feature atlas" AND all:"language model"` | 1 | Reference Feature Atlases (7-9B modeller) | atlas fikri var, kucuk/Turkce model yok |
| *(karsilastirma)* `all:tokenizer AND all:Turkish AND all:morphology` | 27 | 2026'da 2 taze makale: AFM Tokenizer, "Tokens with Meaning" | **bu fikir artik yapilmis** |
| *(karsilastirma)* `all:steganography AND all:"large language model" AND all:detection` | 17 | StegoAttack (EMNLP 2026), tokenization inconsistency | kalabalik |
| *(karsilastirma)* `all:"KV cache" AND all:knowledge AND all:reuse` | 23 | CacheGen, CacheBlend, RelayCaching, DMoE | sistem tarafi dolu |
| *(karsilastirma)* `all:"item response theory" AND all:"language model" AND all:judge` | 6 | AGORA (2026) | fikir alinmis |

## Iddia

> **Turkce bir dil modelinde morfolojik olgulari (unlu uyumu, hal ekleri, soru eki,
olumsuzluk) kodlayan seyrek (sparse) ozelliklerin ilk nedensel haritasi.**

"Nedensel" kelimesi kritik: sadece "su ozellik su token'larda aktif" demiyoruz;
ozelligi **silince** (ablation) ve **yonlendirince** (steering) davranisin nasil
degistigini olcuyoruz. Bu, korelasyonu nedensellige ceviren adimdir.

## Neden bu bosluk hala bos?

1. SAE literatürü Ingilizce ve buyuk modeller (9B+) uzerine kurulu: Gemma Scope,
   Llama Scope, Neuronpedia.
2. Coklu-dil SAE calismalari var ama yasakli dil ciftleri uzerinde (Ibranice/Rusca)
   ve *pragmatik register* gibi olgularda; **morfoloji** hic ele alinmamis.
3. Turkce eklemeli bir dil ve **unlu uyumu %100 kural tabanlidir** -> bedava,
   nesnel, tekrarlanabilir altin etiket. Bu, deneysel tasarimi cok guclu kilar.

## Dürüstlük notu

"Daha once yapilmamis" iddiasi mutlak degildir; yayin oncesi tekrar tarama
yapilmali ve yeni cikan makaleler Related Work tablosuna eklenmelidir.
Bu dosya o tablonun baslangicidir.