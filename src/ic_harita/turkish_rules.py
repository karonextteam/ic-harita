"""Turkce icin kural tabanli etiket ureticileri.

Turkce'de unlu uyumu ve soru eki tamamen kural tabanlidir. Bu yuzden
etiketlenmemis metinden *nesnel* etiket uretebiliyoruz; bu da modelin icindeki
Ozelliklerin dogrulanmasi icin bedava bir "altin etiket" kaynagidir."""
from __future__ import annotations

BACK = "aiou"  # a, i, o, u (Turkce karakterler ayri ele alinir)
BACK_VOWELS = "aıou"
FRONT_VOWELS = "eiöü"
VOWELS = BACK_VOWELS + FRONT_VOWELS
ROUNDED = "ouöü"


def vowels(word: str) -> list:
    return [ch for ch in word.lower() if ch in VOWELS]


def last_vowel(word: str) -> str:
    found = vowels(word)
    if not found:
        raise ValueError("unlu harf yok: %r" % (word,))
    return found[-1]


def harmony_class(word: str) -> str:
    """Son unluye gore 'back' (a,i,o,u) ya da 'front' (e,i,o,u)."""
    return "back" if last_vowel(word) in BACK_VOWELS else "front"


def rounded_class(word: str) -> str:
    return "rounded" if last_vowel(word) in ROUNDED else "unrounded"


def question_particle(word: str) -> str:
    table = {
        ("back", "unrounded"): "mı",
        ("back", "rounded"): "mu",
        ("front", "unrounded"): "mi",
        ("front", "rounded"): "mü",
    }
    return table[(harmony_class(word), rounded_class(word))]


def locative_suffix(word: str) -> str:
    return "da" if harmony_class(word) == "back" else "de"


def plural_suffix(word: str) -> str:
    return "lar" if harmony_class(word) == "back" else "ler"


def accusative_suffix(word: str) -> str:
    table = {
        ("back", "unrounded"): "ı",
        ("back", "rounded"): "u",
        ("front", "unrounded"): "i",
        ("front", "rounded"): "ü",
    }
    suffix = table[(harmony_class(word), rounded_class(word))]
    if word.lower()[-1] in VOWELS:
        return "y" + suffix
    return suffix


def harmony_ok(stem: str, suffix: str) -> bool:
    """suffix icindeki unluler stem'in son unluyle uyumlu mu?"""
    stem_vowels = vowels(stem)
    suffix_vowels = vowels(suffix)
    if not stem_vowels or not suffix_vowels:
        return True
    return all(v in BACK_VOWELS for v in suffix_vowels) == (stem_vowels[-1] in BACK_VOWELS)