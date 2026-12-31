"""paper/main.tex dosyasina renkli/gorsel stil uygular.

Tek seferlik donusum: onsoz paper/preamble_styled.tex ile degistirilir, tablo
basliklari renklendirilir ve Degerlendirme bolumundeki bulgular tcolorbox
kutularina alinir. Idempotent degildir.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "paper" / "main.tex"
PREAMBLE = ROOT / "paper" / "preamble_styled.tex"

text = TEX.read_text(encoding="utf-8")
text = PREAMBLE.read_text(encoding="utf-8") + text[text.index("\\begin{document}"):]

pairs = []

# 1) renkli baslik blogu
pairs.append((r"""\maketitle""", r"""\begin{tcolorbox}[enhanced,colback=ana,colframe=ana!80!black,coltext=white,arc=2mm,boxrule=0pt,left=6mm,right=6mm,top=5mm,bottom=5mm]
\centering
{\small YZM423 --- Büyük Dil Modelleri}\\[3mm]
{\Huge\bfseries İç Harita}\\[3mm]
{\large Seyrek Otomatik Kodlayıcılar ile Türkçe Bir Dil Modelinin İçindeki Morfolojik Özelliklerin Keşfi ve Nedensel Doğrulanması}\\[5mm]
{\normalsize Rabia Sıla Karaca \quad$\cdot$\quad 230212028}\\[1mm]
{\small Ostim Teknik Üniversitesi \quad$\cdot$\quad \texttt{230212028@ostimteknik.edu.tr}}\\[1mm]
{\small Aralık 2026}
\end{tcolorbox}"""))

# 2) tablo baslik satirlarini renklendir
headers = [
    r"Sorgu & Sonuç & Yorum \\",
    r"Olgu & Örnek cümle & Cümle sayısı \\",
    r"Metrik & Koşu A & Koşu B (raporlanan) \\",
    r"Özellik & Kullanım / Etiket & Tetikleyici token'lar \\",
    r"Özellik & Atlas & Olgu & Nedensel & Özg. & acc & dat & loc & abl & plu & pos & que & neg \\",
    r"Soru & Ölçüm & Sonuç & Değerlendirme \\",
]
for h in headers:
    pairs.append(("\\toprule\n" + h, "\\toprule\n\\rowcolor{ana!14} " + h))

# 3) RQ tablosunun ilk sutunu renkli
for cell in [r"RQ1 Ne var?", r"RQ2 Nerede?", r"RQ3 Nedensel mi?"]:
    pairs.append((cell + " &", r"\cellcolor{ana!10} " + cell + " &"))

# 4) Bulgular: ozet kutusu
pairs.append((r"""\section{Bulgular}
\subsection{SAE eğitimi ve hiperparametre duyarlılığı}""",
              r"""\section{Bulgular}
\begin{bulgu}{Üç maddede sonuçlar}
\begin{itemize}[nosep]
  \item 54.005 token aktivasyonu; 512 sözlüklü TopK-SAE varyansın \textbf{\%96,3}'ünü açıklıyor.
  \item En sık kullanılan 15 özellikten 9'u ünlü uyumu, 1'i belirtme hâli eki etiketiyle; \texttt{f0355} yalnızca \emph{mı} token'ında aktif.
  \item Ablasyonda \texttt{f0417} en çok belirtme hâli kümesini bozuyor (özgüllük 0,97); ancak 6 özellikte etiket sızıntısı var (bkz. Bölüm~6).
\end{itemize}
\end{bulgu}

\subsection{SAE eğitimi ve hiperparametre duyarlılığı}"""))

# 5) ornek vaka kutusu (f0417)
pairs.append((r"""\paragraph{Örnek vaka: \texttt{f0417}.}""",
              r"""\begin{bulgu}{Örnek vaka: \texttt{f0417}}"""))
pairs.append((r"""için \emph{gerekli} olduğuna dair nedensel kanıttır.""",
              r"""için \emph{gerekli} olduğuna dair nedensel kanıttır.
\end{bulgu}"""))

# 6) Degerlendirme: kriter + bulgu kutulari
pairs.append((r"""\paragraph{Önceden belirlenen kriterler.}""",
              r"""\begin{bulgu}{Önceden belirlenen kriterler}"""))
pairs.append((r"""\subsection{Ölçüm yönteminin değerlendirilmesi}""",
              r"""\end{bulgu}

\subsection{Ölçüm yönteminin değerlendirilmesi}"""))
pairs.append((r"""\paragraph{(a) Maskeleme stratejisi sonucu doğrudan değiştirir.}""",
              r"""\begin{bulgu}{(a) Maskeleme stratejisi sonucu doğrudan değiştirir}"""))
pairs.append((r"""\paragraph{(b) Etiket tanımları kıyaslanabilir değildi.}""",
              r"""\end{bulgu}

\begin{bulgu}{(b) Etiket tanımları kıyaslanabilir değildi}"""))
pairs.append((r"""\paragraph{(c) Etiket sızıntısı (confounding).}""",
              r"""\end{bulgu}

\begin{uyari}{(c) Etiket sızıntısı (confounding)}"""))
pairs.append((r"""\paragraph{(d) Ölçüm doygunluğu.}""",
              r"""\end{uyari}

\begin{bulgu}{(d) Ölçüm doygunluğu}"""))
pairs.append((r"""\paragraph{(e) EV / ölü özellik ödünleşimi.}""",
              r"""\end{bulgu}

\begin{bulgu}{(e) EV / ölü özellik ödünleşimi}"""))
pairs.append((r"""\paragraph{(f) İstatistiksel güç.}""",
              r"""\end{bulgu}

\begin{bulgu}{(f) İstatistiksel güç}"""))
pairs.append((r"""\subsection{Geçerlilik tehditleri}""",
              r"""\end{bulgu}

\subsection{Geçerlilik tehditleri}"""))
pairs.append((r"""\subsection{Geçerlilik tehditleri}
\begin{itemize}""",
              r"""\subsection{Geçerlilik tehditleri}
\begin{uyari}{Beş geçerlilik tehdidi}
\begin{itemize}"""))
pairs.append((r"""\end{itemize}""", r"""\end{itemize}
\end{uyari}"""))
pairs.append((r"""\subsection{İyileştirme önerileri}
\begin{enumerate}[label=\textbf{\arabic*.},itemsep=2pt]""",
              r"""\subsection{İyileştirme önerileri}
\begin{oneri}{Yedi somut öneri}
\begin{enumerate}[label=\textbf{\arabic*.},itemsep=2pt]"""))
pairs.append((r"""\section{Sonuç ve Gelecek Çalışmalar}""",
              r"""\end{oneri}

\section{Sonuç ve Gelecek Çalışmalar}"""))

missing = []
for old, new in pairs:
    if old not in text:
        missing.append(old[:70].replace("\n", " "))
        continue
    text = text.replace(old, new, 1)

TEX.write_text(text, encoding="utf-8", newline="\n")
print("uygulanan: %d / %d" % (len(pairs) - len(missing), len(pairs)))
for item in missing:
    print("BULUNAMADI:", item)