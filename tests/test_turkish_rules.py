import pytest

from ic_harita import turkish_rules as tr


def test_harmony_class_back():
    assert tr.harmony_class("kitap") == "back"
    assert tr.harmony_class("masa") == "back"


def test_harmony_class_front():
    assert tr.harmony_class("kalem") == "front"
    assert tr.harmony_class("çiçek") == "front"


def test_question_particle():
    assert tr.question_particle("aldı") == "mı"
    assert tr.question_particle("gördü") == "mü"
    assert tr.question_particle("okudu") == "mu"
    assert tr.question_particle("geldi") == "mi"


def test_locative_and_plural():
    assert tr.locative_suffix("kitap") == "da"
    assert tr.locative_suffix("ev") == "de"
    assert tr.plural_suffix("kitap") == "lar"
    assert tr.plural_suffix("ev") == "ler"


def test_accusative_after_vowel():
    assert tr.accusative_suffix("masa") == "yı"
    assert tr.accusative_suffix("kapı") == "yı"


def test_accusative_after_consonant():
    assert tr.accusative_suffix("kitap") == "ı"
    assert tr.accusative_suffix("göz") == "ü"
    assert tr.accusative_suffix("kuş") == "u"


def test_harmony_ok():
    assert tr.harmony_ok("kitap", "lar")
    assert tr.harmony_ok("ev", "ler")
    assert not tr.harmony_ok("kitap", "ler")


def test_last_vowel_error():
    with pytest.raises(ValueError):
        tr.last_vowel("krk")