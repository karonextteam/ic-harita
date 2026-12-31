"""main.tex icin derleme oncesi basit saglik kontrolu (LaTeX kurulu olmadan)."""
import re
import sys
from collections import Counter
from pathlib import Path


def check(path: Path) -> int:
    text = path.read_text(encoding="utf-8")
    problems = []

    begins = Counter(re.findall(r"\\begin\{([^}]+)\}", text))
    ends = Counter(re.findall(r"\\end\{([^}]+)\}", text))
    for env in sorted(set(begins) | set(ends)):
        if begins[env] != ends[env]:
            problems.append("ortam dengesiz: %s (%d/%d)" % (env, begins[env], ends[env]))

    body = text.replace("\\{", "").replace("\\}", "")
    if body.count("{") != body.count("}"):
        problems.append("suslu parantez dengesiz: %d vs %d" % (body.count("{"), body.count("}")))

    cites = set()
    for group in re.findall(r"\\cite\{([^}]+)\}", text):
        for key in group.split(","):
            cites.add(key.strip())
    bibs = set(k.strip() for k in re.findall(r"\\bibitem\{([^}]+)\}", text))
    if cites - bibs:
        problems.append("cite ama bibitem yok: %s" % ", ".join(sorted(cites - bibs)))
    if bibs - cites:
        problems.append("UYARI: bibitem ama cite yok: %s" % ", ".join(sorted(bibs - cites)))

    for i, block in enumerate(re.findall(r"\\begin\{lstlisting\}.*?\\end\{lstlisting\}", text, re.S)):
        bad = sorted({ch for ch in block if ord(ch) > 127})
        if bad:
            problems.append("lstlisting #%d ASCII disi karakter: %s" % (i + 1, "".join(bad)))

    labels = set(re.findall(r"\\label\{([^}]+)\}", text)) | set(re.findall(r"label=\{([^}]+)\}", text))
    refs = set(re.findall(r"\\(?:ref|eqref)\{([^}]+)\}", text))
    for ref in sorted(refs - labels):
        problems.append("ref ama label yok: %s" % ref)

    print("dosya: %s (%d karakter)" % (path.name, len(text)))
    print("ortam cesidi: %d | cite: %d | bibitem: %d | label: %d | ref: %d"
          % (len(begins), len(cites), len(bibs), len(labels), len(refs)))
    if problems:
        print("SORUNLAR:")
        for item in problems:
            print("  -", item)
        return 1
    print("OK: sorun bulunmadi")
    return 0


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("paper/main.tex")
    sys.exit(check(target))