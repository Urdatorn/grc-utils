import pytest

import grc_utils as g


@pytest.mark.parametrize("syl, heavy", [
    ("πὶς", True), ("λε", False), ("α", False), ("πή", True), ("τῶ", True), ("α_", True),
    ("ᾱ", True), ("α^", False), ("ναι", True), ("τοῦ", True), ("ᾳ", True), ("", False), ("·", False),
])
def test_heavy(syl, heavy):
    assert g.heavy(syl) is heavy


@pytest.mark.parametrize("syl, syllables, is_open", [
    ("λέ", ["λέ", "γω"], True),
    ("λέξ", ["λέξ", "ις"], False),
    ("πὶς", ["ἐλ", "πὶς"], True),    # final single consonant: open in abstracto
    ("·", ["·"], False),             # no letters
    ("", [], False),
])
def test_open_syllable_in_word(syl, syllables, is_open):
    assert g.open_syllable_in_word(syl, syllables) is is_open


@pytest.mark.parametrize("next_word, is_open", [("ἀνθρώπου", True), ("δὲ", False), ("", False)])
def test_open_syllable_in_synapheia(next_word, is_open):
    assert g.is_open_syllable_in_word_in_synapheia("πὶς", ["ἐλ", "πὶς"], next_word) is is_open
