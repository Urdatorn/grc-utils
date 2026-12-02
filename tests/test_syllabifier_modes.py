'''
syllabifier(text, mode='verse' | 'prose'): how consonants are resyllabified across punctuation.

In verse (synapheia) a word-final consonant joins a following vowel-initial word across any
punctuation. In prose, a full stop, ano teleia, question mark (;) or quotation mark marks a
pause, across which nothing moves; commas do not.

    pip install -e . pytest
    pytest tests
'''
import importlib

import pytest

from grc_utils import normalize_word

syllabifier = importlib.import_module("grc_utils.syllabifier").syllabifier  # the package attribute is the function


@pytest.mark.parametrize("text, verse, prose", [
    ("λέξις, ὁ δὲ", ["λέξ", "ι", "ς, ὁ ", "δὲ"], ["λέξ", "ι", "ς, ὁ ", "δὲ"]),     # comma: no pause
    ("λέξις. Ὁ δὲ", ["λέξ", "ι", "ς. Ὁ ", "δὲ"], ["λέξ", "ις. ", "Ὁ ", "δὲ"]),     # full stop
    ("λέξις· ὁ δὲ", ["λέξ", "ι", "ς· ὁ ", "δὲ"], ["λέξ", "ις· ", "ὁ ", "δὲ"]),     # ano teleia U+00B7
    ("λέξις· ὁ δὲ", ["λέξ", "ι", "ς· ὁ ", "δὲ"], ["λέξ", "ις· ", "ὁ ", "δὲ"]),     # ano teleia U+0387
    ("λέξις… ὁ δὲ", ["λέξ", "ι", "ς… ὁ ", "δὲ"], ["λέξ", "ις… ", "ὁ ", "δὲ"]),     # ellipsis
    ("Σωκράτης,” ἦ δ' ὅς", ["Σωκ", "ρά", "τη", "ς,” ἦ ", "δ' ὅς"],                  # closing quote
     ["Σωκ", "ρά", "της,” ", "ἦ ", "δ' ὅς"]),
    ("δ' ὅς, “ὄνομα", ["δ' ὅ", "ς, “ὄ", "νο", "μα"], ["δ' ὅς, ", "“ὄ", "νο", "μα"]),  # opening quote
    ("ἄνθρωπος. Πρῶτον", ["ἄν", "θρω", "πος. Π", "ρῶ", "τον"],                        # onset stays after a pause
     ["ἄν", "θρω", "πος. ", "Πρῶ", "τον"]),
    ("ταῦτ’ ἐθέλῃς", ["ταῦ", "τ’ ἐ", "θέ", "λῃς"], ["ταῦ", "τ’ ἐ", "θέ", "λῃς"]),     # ’ is elision, not a quote
    ("τὰ δ᾿, ἠΰτε", ["τὰ ", "δ᾿, ἠ", "ΰ", "τε"], ["τὰ ", "δ᾿, ἠ", "ΰ", "τε"]),       # ᾿ as apostrophe
])
def test_modes(text, verse, prose):
    assert syllabifier(text) == verse                 # verse is the default
    assert syllabifier(text, mode="verse") == verse
    assert syllabifier(text, mode="prose") == prose


@pytest.mark.parametrize("mode", ["verse", "prose"])
@pytest.mark.parametrize("text", [
    "ἔχει δ' οὕτως ἡ τοῦ Ματθαίου λέξις· Ὁ δὲ ἀρχιερεὺς",
    "Οὔκουν σοί γε,” ἦ δ' ὅς, “ὄνομα Ἑρμογένης.",
    "· πατρός",
    "— ὦ ἄνθρωπε. ",
])
def test_round_trip(text, mode):
    assert "".join(syllabifier(text, mode=mode)) == normalize_word(text)


def test_unknown_mode():
    with pytest.raises(ValueError):
        syllabifier("λόγος", mode="epic")


@pytest.mark.parametrize("text, expected", [
    ("«ἄνδρα»", ["«ἄν", "δρα»"]),
    ("(ἄνδρα)", ["(ἄν", "δρα)"]),
    ("“ὄνομα", ["“ὄ", "νο", "μα"]),
    ("— ὦ ἄνθρωπε. ", ["— ὦ ", "ἄν", "θρω", "πε. "]),
    ("· πατρός", ["· πατ", "ρός"]),
])
def test_leading_punctuation(text, expected):
    assert syllabifier(text) == expected
