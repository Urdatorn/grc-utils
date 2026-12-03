import unicodedata as ud

import pytest

import grc_utils as g


@pytest.mark.parametrize("word, properispomenon, paroxytone, proparoxytone", [
    ("λελυμένος", False, True, False),
    ("λόγος", False, True, False),
    ("Ἄργος", False, True, False),
    ("Ἆργος", True, False, False),
    ("ἄνθρωπος", False, False, True),
    ("Ἄλογος", False, False, True),
    ("ὁδός", False, False, False),
    ("καί", False, False, False),
])
def test_accent_classes(word, properispomenon, paroxytone, proparoxytone):
    assert (g.properispomenon(word), g.paroxytone(word), g.proparoxytone(word)) == \
        (properispomenon, paroxytone, proparoxytone)


@pytest.mark.parametrize("word, ultima, penultima", [
    ("ποτιδέρκομαι", "μαι", "κο"), ("καί", "καί", ""), ("", "", ""),
])
def test_ultima_penultima(word, ultima, penultima):
    assert (g.ultima(word), g.penultima(word)) == (ultima, penultima)


@pytest.mark.parametrize("syl, long", [
    (ud.normalize("NFC", "ᾱ́"), True), (ud.normalize("NFC", "ῑ́"), True), (ud.normalize("NFC", "ῡ́"), True),
    ("ή", True), ("ά", False), ("ά_", True),
])
def test_long_acute(syl, long):
    assert bool(g.long_acute(syl)) is long


@pytest.mark.parametrize("syl, short", [
    ("λος", True), ("ου", False), ("κει", False), ("ται", True), ("ταις", False), ("μοι", True),
    ("κα^", True), ("τω", False),
])
def test_short_vowel(syl, short):
    assert g.short_vowel(syl) is short


@pytest.mark.parametrize("word, decided", [("ἴον", True), ("ἴου", False), ("ἴα", False)])
def test_sotera_rule_penultima(word, decided):
    assert g.paroxytone_short_ultima_with_dichronon_only_in_penultima(word) is decided


@pytest.mark.parametrize("word, n", [("ἀνάγκη", 1), ("ἄλογος", 1), ("ἄδικος", 2)])
def test_count_ambiguous(word, n):
    assert g.count_ambiguous_dichrona_in_open_syllables(word) == n


def test_word_with_real_dichrona():
    assert g.word_with_real_dichrona("ῥωπήϊα")   # diaeresis: ι is a vowel of its own
    assert not g.word_with_real_dichrona("ταὐτό")
    assert not g.word_with_real_dichrona("ᾠδή")  # subscript: always long
