# Yontem

## 1. Model ve katman

- Baslangic modeli: `dbmdz/distilbert-base-turkish-cased` (6 katman, 768 gizli boyut)
- Yedekler: `dbmdz/bert-base-turkish-cased`, `bert-base-multilingual-cased`
- `hidden_states[k]` = k. blogun cikisi. `layer=-2` -> son katmandan bir onceki.
- `resolve_layer()` negatif indeksi pozitife cevirir; hook icin katman modulu
  `hidden_states[k]`'nin uretildigi blogun kendisidir (index k-1).

## 2. Aktivasyon toplama

Korpus: `corpus.py` ile uretilen ~14.000 etiketli Turkce cumle
(8 olgu: belirtme, yonelme, bulunma, ayrilma, cogul, iyelik, soru, olumsuzluk).
Her token icin residual stream vektoru `h in R^768` kaydedilir.

## 3. TopK SAE

```
a = topk(relu(W_enc (h - b_dec) + b_enc), k)      # kodlama (k adet aktif ozellik)
h_hat = W_dec a + b_dec                            # cozme
L = ||h - h_hat||^2
```

- Sozluk boyutu: 2048 (config ile degistirilebilir), k = 24
- Her optimizasyon adimindan sonra `W_dec` sutunlari birim norma cekilir
- Metrikler: aciklanan varyans, MSE, L0 (token basina aktif ozellik),
  olu (dead) ozellik sayisi

## 4. Ozellik atlasi

Her ozellik icin:
- kullanim frekansi (kac token'da aktif),
- en yuksek aktivasyonlu k token ve onlarin cumleleri,
- otomatik etiket: en yuksek tetikleyicilerin unlu uyumu sinifina bakilir;
  saflik >= 0.8 ise `unlu-uyumu:back|front`, degilse `token:<ilk token>`.

## 5. Nedensel mudahaleler

Katman cikisina forward hook takilir:

- **Ablasyon**: `h' = h - a_f * d_f`  (ozelligin katkisi cikarilir)
- **Yonlendirme**: `h' = h + alpha * d_f`  (ozellik yonu eklenir)

Her olgu icin ayri MLM kaybi olculur (deterministik %15 maskeleme).
Fark `Delta = loss(mudahale) - loss(temel)` olarak raporlanir.
En cok etkilenen olgu ozelligin **nedensel etiketi** olur; `ozgulluk` =
(max Delta) - (ortalama Delta) ozelligin ne kadar secici oldugunu gosterir.

## 6. Ozellik makbuzu

`receipt` komutu bir cumleyi modele verir ve en cok aktif olan ozellikleri
etiketleriyle listeler: "model bu cumleyi islerken su ic ozellikler yandi".

## 7. Sinirlamalar

- Korpus sentetik ve sablon tabanli; gercek metin dagilimi daha gurultulu.
- Tek katman analiz edilir; katmanlar arasi karsilastirma yol haritasinda.
- BERT benzeri maskeli model kullanilir; uretken (decoder-only) model icin
  ayni pipeline `output_hidden_states` sayesinde calisir ama olcum farklidir.
- Kucuk sozluk (2048) ile sinirli sayida ozellik kesfedilir.