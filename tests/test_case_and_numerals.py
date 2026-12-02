import unicodedata as ud

import pytest

import grc_utils as g


@pytest.mark.parametrize("word", ["ἀθηνᾶ", "αἰσχύλος", "ὑπὲρ", "ῥόδον", "ἠέλιος", "ᾠδῇ", "ῥῆμα", "σ' ἐγώ", "τί;"])
def test_case_round_trip(word):
    assert g.lower_grc(g.upper_grc(word)) == word


def test_upper_has_no_lower_case_letters():
    assert g.upper_grc("ὑπὲρ τοῦ λόγου") == "ὙΠῈΡ ΤΟΥ͂ ΛΌΓΟΥ"


def test_final_sigma():
    assert g.lower_grc("ΛΌΓΟΣ, ΣΟΦΌΣ") == "λόγος, σοφός"


def test_no_macrons():
    assert g.no_macrons(ud.normalize("NFC", "ᾱ̓́ᾰ")) == ud.normalize("NFC", "ἄα")
    assert g.no_macrons("τί;") == "τί;"   # Greek question mark is kept


@pytest.mark.parametrize("tok, is_num", [
    ("ιβ'", True), ("α'", True), ("͵α", True), ("͵αφκγ'", True), ("καί", False), ("α", False),
])
def test_numerals(tok, is_num):
    assert g.is_greek_numeral(tok) is is_num
