# Ic Harita - Otomatik Deney Raporu

Bu dosya `py run_all.py` tarafindan uretilir.

## 1. Model ve katman

| Alan | Deger |
|:--|:--|
| Model | models/distilbert-tr |
| Gizli boyut (d_model) | 768 |
| Katman sayisi | 6 |
| Aktivasyon katmani (index) | 5 |
| Toplanan token | 54005 |

## 2. SAE egitimi

| Metrik | Deger |
|:--|:--|
| Aciklanan varyans | 0.9631 |
| MSE | 0.010552 |
| L0 (token basina aktif ozellik) | 16.0 |
| Olu ozellik | 321 / 512 |
| Egitim token | 54005 |
| Sure (sn) | 20.3 |

## 3. Ozellik atlasi (en cok kullanilan 15 ozellik)

| Ozellik | Kullanim | Etiket | Olgu | Tetikleyiciler |
|:--|:--|:--|:--|:--|
| f0209 | 0.8564 | unlu-uyumu:front | accusative | gördü, gördü, gördü, gördü, gördü |
| f0015 | 0.8563 | unlu-uyumu:back | plural | okudu, okudu, okudu, okudu, okudu |
| f0312 | 0.6226 | token:köpek | locative | köpek, köpek, köpek, kuş, kuş |
| f0417 | 0.4889 | token:köpeği | accusative | köpeği, kuşu, köpeği, çiçeği, kuşu |
| f0107 | 0.4653 | unlu-uyumu:front | accusative | köpeği, sözü, sözü, köpeği, köpeği |
| f0355 | 0.4255 | unlu-uyumu:back | question | mı, mı, mı, mı, mı |
| f0169 | 0.3769 | unlu-uyumu:front | plural | gül, kalem, kalem, kalem, gül |
| f0132 | 0.3221 | unlu-uyumu:back | question | kapıyı, kapıyı, kapıyı, kapıyı, kapıyı |
| f0097 | 0.2994 | unlu-uyumu:back | negation | ##dı, ##dı, ##dı, ##dı, ##dı |
| f0319 | 0.2883 | token:[CLS] | question | [CLS], [CLS], [CLS], [CLS], [CLS] |
| f0375 | 0.2875 | token:[CLS] | plural | [CLS], [CLS], [CLS], [CLS], [CLS] |
| f0254 | 0.2829 | token:. | plural | ., ., ., ., . |
| f0170 | 0.2775 | unlu-uyumu:front | plural | Ayşe, Ayşe, Ayşe, Ayşe, Ayşe |
| f0433 | 0.2761 | token:? | question | ?, ?, ?, ?, ? |
| f0280 | 0.2399 | unlu-uyumu:back | accusative | aldı, aldı, aldı, aldı, aldı |

## 4. Nedensel testler (ablasyon / yonlendirme)

Temel MLM kaybi: ablative=5.7885, accusative=7.1172, dative=4.7125, locative=7.2300, negation=3.8006, plural=9.8679, possessive=5.0425, question=0.0680

| Ozellik | Atlas etiketi | Olgu etiketi | Nedensel etiket | Ozgulluk | accusative | dative | locative | ablative | plural | possessive | question | negation |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| f0209 | unlu-uyumu:front | accusative | possessive | 0.9011 | 1.7775 | 1.0072 | 1.6605 | 0.4533 | 0.4950 | 1.9394 | 0.1144 | 0.8592 |
| f0015 | unlu-uyumu:back | plural | negation | 1.6138 | 0.8697 | 0.8142 | 0.7496 | 1.0662 | 0.2938 | 1.0886 | 0.6568 | 2.6356 |
| f0312 | token:köpek | locative | dative | 0.7386 | 0.0971 | 0.5164 | -0.1554 | -0.6513 | -0.0545 | -0.0039 | 0.0039 | -1.5294 |
| f0417 | token:köpeği | accusative | accusative | 0.9707 | 1.2726 | 0.1006 | 0.3782 | -0.0311 | 0.3251 | 0.2090 | 0.0133 | 0.1476 |
| f0107 | unlu-uyumu:front | accusative | ablative | 0.4533 | 0.4320 | 0.1975 | 0.2280 | 0.6317 | -0.3094 | 0.0796 | 0.0678 | 0.1000 |
| f0355 | unlu-uyumu:back | question | negation | 0.8445 | 0.1179 | 0.0867 | -0.0430 | -0.2662 | -0.4202 | 0.3784 | 0.0796 | 0.9556 |
| f0169 | unlu-uyumu:front | plural | negation | 0.4158 | 0.2681 | 0.1350 | -0.0996 | -0.8334 | -0.0778 | 0.1176 | -0.0100 | 0.4038 |
| f0132 | unlu-uyumu:back | question | ablative | 0.2806 | 0.0243 | 0.0509 | -0.0970 | 0.2809 | -0.1303 | 0.0400 | -0.0060 | -0.1600 |
| f0097 | unlu-uyumu:back | negation | plural | 0.3486 | 0.0318 | -0.1299 | -0.0566 | 0.2007 | 0.2640 | -0.0524 | -0.0238 | -0.9104 |
| f0319 | token:[CLS] | question | plural | 0.4019 | -0.0393 | 0.3906 | 0.2279 | -0.3345 | 0.4900 | -0.2704 | -0.0112 | 0.2518 |
| f0375 | token:[CLS] | plural | dative | 0.5093 | 0.0236 | 0.6045 | 0.2188 | 0.0644 | -0.0642 | -0.0981 | 0.0936 | -0.0807 |
| f0254 | token:. | plural | accusative | 0.4634 | 0.4519 | -0.0029 | 0.0730 | -0.2161 | 0.0197 | -0.1272 | 0.0259 | -0.3161 |
| f0170 | unlu-uyumu:front | plural | negation | 0.1020 | 0.1002 | 0.0274 | 0.0736 | 0.0238 | -0.0750 | 0.1009 | -0.0021 | 0.1521 |
| f0433 | token:? | question | negation | 0.6564 | 0.0476 | 0.0619 | 0.0458 | -0.2516 | -0.2591 | -0.0229 | 0.3090 | 0.7403 |
| f0280 | unlu-uyumu:back | accusative | accusative | 0.2980 | 0.5225 | 0.0786 | 0.1502 | 0.2644 | -0.0709 | 0.3719 | -0.0062 | 0.4862 |
| f0205 | token:? | question | negation | 0.2291 | 0.0106 | -0.0439 | -0.0315 | -0.0756 | 0.0339 | 0.0299 | 0.0024 | 0.2513 |

Cumle-duzeyi olgu etiketi ile nedensel etiket ortusen ozellik: 2 / 16
