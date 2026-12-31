"""Turkce sentetik cumle ureticisi (etiketli).

Iki isi birden goruyor:
  1) SAE egitimi icin etiketsiz metin (yalnizca cumleler),
  2) Nedensel testler icin *etiketli* sonda (probe) cumleleri:
     hangi cumlede hangi olgu (belirtme, yonelme, bulunma, ...) var.
"""
from __future__ import annotations

import random
from dataclasses import asdict, dataclass
from itertools import product

from . import turkish_rules as tr

# (yalin, belirtme, yonelme, bulunma, ayrilma, cogul, iyelik 1sg)
NOUNS = [
    ("kitap", "kitabı", "kitaba", "kitapta", "kitaptan", "kitaplar", "kitabım"),
    ("kalem", "kalemi", "kaleme", "kalemde", "kalemden", "kalemler", "kalemim"),
    ("çiçek", "çiçeği", "çiçeğe", "çiçekte", "çiçekten", "çiçekler", "çiçeğim"),
    ("masa", "masayı", "masaya", "masada", "masadan", "masalar", "masam"),
    ("köpek", "köpeği", "köpeğe", "köpekte", "köpekten", "köpekler", "köpeğim"),
    ("göz", "gözü", "göze", "gözde", "gözden", "gözler", "gözüm"),
    ("ev", "evi", "eve", "evde", "evden", "evler", "evim"),
    ("yol", "yolu", "yola", "yolda", "yoldan", "yollar", "yolum"),
    ("söz", "sözü", "söze", "sözde", "sözden", "sözler", "sözüm"),
    ("kapı", "kapıyı", "kapıya", "kapıda", "kapıdan", "kapılar", "kapım"),
    ("araba", "arabayı", "arabaya", "arabada", "arabadan", "arabalar", "arabam"),
    ("bebek", "bebeği", "bebeğe", "bebekte", "bebekten", "bebekler", "bebeğim"),
    ("kağıt", "kağıdı", "kağıda", "kağıtta", "kağıttan", "kağıtlar", "kağıdım"),
    ("deniz", "denizi", "denize", "denizde", "denizden", "denizler", "denizim"),
    ("üzüm", "üzümü", "üzüme", "üzümde", "üzümden", "üzümler", "üzümüm"),
    ("köy", "köyü", "köye", "köyde", "köyden", "köyler", "köyüm"),
    ("gül", "gülü", "güle", "gülde", "gülden", "güller", "gülüm"),
    ("kuş", "kuşu", "kuşa", "kuşta", "kuştan", "kuşlar", "kuşum"),
]

SUBJECTS = ["Ali", "Ayşe", "Murat", "Zeynep", "Öğretmen", "Çocuk", "Kedi",
            "Öğrenci", "Adam", "Kadın"]

VERBS = ["aldı", "gördü", "buldu", "sattı", "yıkadı", "okudu", "taşıdı",
         "sakladı", "boyadı", "açtı"]

NEGATED = ["almadı", "görmedi", "bulmadı", "satmadı", "yıkamadı", "okumadı",
           "taşımadı", "saklamadı", "boyamadı", "açmadı"]

PHENOMENA = ["accusative", "dative", "locative", "ablative", "plural",
             "possessive", "question", "negation"]


@dataclass(frozen=True)
class Item:
    text: str
    phenomenon: str
    suffix_word: str
    harmony: str

    def to_dict(self) -> dict:
        return asdict(self)


def _generate():
    seen = set()
    for (nom, acc, dat, loc, abl, plu, pos), subj in product(NOUNS, SUBJECTS):
        for verb, neg in zip(VERBS, NEGATED):
            candidates = [
                ("accusative", "%s %s %s." % (subj, acc, verb), acc),
                ("negation", "%s %s %s." % (subj, acc, neg), neg),
                ("dative", "%s %s baktı." % (subj, dat), dat),
                ("locative", "%s %s durdu." % (subj, loc), loc),
                ("ablative", "%s %s geldi." % (subj, abl), abl),
                ("plural", "%s %s %s." % (subj, plu, verb), plu),
                ("possessive", "%s %s durdu." % (pos, loc), pos),
                ("question", "%s %s %s %s?" % (subj, acc, verb,
                                                tr.question_particle(verb)),
                 tr.question_particle(verb)),
            ]
            for phen, text, word in candidates:
                text = text[0].upper() + text[1:]
                if text in seen:
                    continue
                seen.add(text)
                yield Item(text, phen, word, tr.harmony_class(word))


def build_corpus() -> list:
    """Tum etiketli cumleleri dondurur (deterministik)."""
    return list(_generate())


def corpus_texts() -> list:
    return [item.text for item in build_corpus()]


def probe_sets(n_per: int = 12, seed: int = 0) -> dict:
    """Her olgudan n_per cumlelik dengeli sonda kumeleri."""
    rng = random.Random(seed)
    buckets = {phen: [] for phen in PHENOMENA}
    for item in build_corpus():
        buckets[item.phenomenon].append(item)
    out = {}
    for phen, items in buckets.items():
        rng.shuffle(items)
        out[phen] = items[:n_per]
    return out


def stats() -> dict:
    items = build_corpus()
    counts = {}
    for item in items:
        counts[item.phenomenon] = counts.get(item.phenomenon, 0) + 1
    harmony = {}
    for item in items:
        harmony[item.harmony] = harmony.get(item.harmony, 0) + 1
    return {"sentences": len(items), "per_phenomenon": counts, "harmony": harmony}