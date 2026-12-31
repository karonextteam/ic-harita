# Overleaf / LaTeX raporu

Bu klasordeki `main.tex`, projenin **tek dosyalik** LaTeX raporudur: kaynaklar
`thebibliography` ile icine gomulmustur, ek `.bib` veya gorsel dosyasi gerekmez.

## Overleaf'e yukleme (3 yol)

### Yol 1 - Tek dosya (en hizli)
1. Overleaf'te **New Project -> Blank Project** acin.
2. `main.tex` icerigini kopyalayip Overleaf'teki `main.tex` dosyasinin uzerine yazin.
3. **Menu -> Compiler: pdfLaTeX** secin, **Recompile**'a basin.

### Yol 2 - Zip olarak yukleme
1. `ic-harita-overleaf.zip` dosyasini Overleaf'te **New Project -> Upload Project** ile yukleyin.
2. Compiler: pdfLaTeX (varsayilan gelir).

### Yol 3 - GitHub'dan iceri alma
1. Overleaf: **New Project -> Import from GitHub** -> `karonextteam/ic-harita`.
2. Overleaf kokte `run_all.py`'yi ana dosya sanabilir; **Menu -> Main document**
alanini `paper/main.tex` olarak degistirin.

> **Not:** Derleme pdfLaTeX icin ayarlanmistir (utf8 girdi + T1 font + lmodern).
> XeLaTeX'e gecerseniz `babel`/`fontspec` eklemeniz gerekir; gerekmez.

## Yerel derleme

```bash
cd paper
pdflatex main.tex
pdflatex main.tex   # icindekiler ve referanslar icin ikinci gecis
# veya
latexmk -pdf main.tex
```

Derleme oncesi saglik kontrolu (LaTeX kurulu olmasa da calisir):

```bash
py scripts/check_tex.py paper/main.tex
```

Bu kontrol ortam/parantez dengesini, `\cite` ile `\bibitem` eslesmesini,
`\ref` ile `\label` eslesmesini ve `lstlisting` bloklarinda ASCII disi karakter olup
olmadigini denetler.

## Raporun yapisi

| Bolum | Icerik |
|---|---|
| Ozet | Arastirma sorusu, yontem, ana sayisal sonuclar |
| 1 Giris | Motivasyon, RQ1-RQ3, katkilar |
| 2 Ilgili calismalar | arXiv tarama tablosu (Tablo 1), yenilik konumu |
| 3 Veri ve yontem | Korpus, aktivasyon, TopK-SAE (denklemler), atlas, ablasyon/steering |
| 4 Deneysel kurulum | Donanim/yazilim, model, sonda kumeleri |
| 5 Bulgular | Tablo 2-5: korpus, SAE kosulari, atlas, ablasyon matrisi + makbuz |
| 6 Degerlendirme | RQ bazli degerlendirme, **olcum yonteminin degerlendirilmesi**, gecerlilik tehditleri, oneriler |
| 7 Sonuc | Ozet ve gelecek calismalar |
| Kaynaklar | 21 referans (arXiv kimlikleriyle) |
| Ek A | Komutlar ve tekrarlanabilirlik |

## Sayilar nereden geliyor?

Tum tablo ve metin icindeki sayilar `results/report.md`, `results/causal.json` ve
`results/summary.json` dosyalarindan alinmistir (tek kosu, seed=0,
model: `dbmdz/distilbert-base-turkish-cased`, katman indeksi 5).
## Gorsel stil (renkli surum)

Rapor renkli olarak duzenlenmistir:

- **Renkler:** koyu mavi `ana` (#1F4E79) basliklar ve tablo basliklari, kirmizi
  `vurgu` (#C0392B) uyarilar, yesil `yesil` (#1E8449) oneriler.
- **Renkli kutular (tcolorbox):**
  - `bulgu` (mavi) - bulgular ve olcum degerlendirmeleri
  - `uyari` (kirmizi) - etiket sizintisi ve gecerlilik tehditleri
  - `oneri` (yesil) - iyilestirme onerileri
- **Renkli basliklar:** `titlesec` ile bolum basliklari mavi ve alti cizgili.
- **Renkli tablo basliklari:** `\rowcolor{ana!14}`; RQ tablosunun ilk sutunu
  `\cellcolor{ana!10}` ile vurgulanmistir.
- **Renkli baglantilar:** `hyperref` (link mavi, cite yesil, url kirmizi).
- **Renkli baslik blogu:** kapak yerine mavi tcolorbox.

Gerekli ek paketler Overleaf'te hazir gelir: `xcolor`, `tcolorbox`, `titlesec`,
`booktabs`, `fancyhdr`, `listings`.

> Duz (renksiz) surum git gecmisinde durur: `git show 5f89164:paper/main.tex`

Stili yeniden uygulamak gerekirse (yalnizca duz surum uzerinde calisir):

```bash
py scripts/style_paper.py
```