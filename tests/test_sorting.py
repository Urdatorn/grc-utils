import unicodedata as ud

import pytest

from grc_utils import sort_grc, sort_key
from grc_utils.sorting import ALPHABET, _EQUIVALENT, _LIGATURES, _clusters

# every named character of the Greek and Coptic (minus Coptic) and Greek Extended blocks
GREEK = [chr(c) for r in (range(0x370, 0x400), range(0x1F00, 0x2000)) for c in r
         if ud.name(chr(c), "") and "COPTIC" not in ud.name(chr(c))]


def test_alphabet_before_diacritics():
    assert sort_grc(["ὦ", "ἄλφα", "βῆτα", "Ζεύς", "ζῷον", "ἀγαθός"]) == ["ἀγαθός", "ἄλφα", "βῆτα", "Ζεύς", "ζῷον", "ὦ"]


@pytest.mark.parametrize("ordered", [
    ["α", "ά", "ᾶ", "ὰ"],                 # no accent, acute, circumflex, grave
    ["ἀ", "ἁ"],                           # lenis before asper
    ["ἄ", "ἆ", "ἂ", "ἅ", "ἇ", "ἃ"],       # breathing first, then accent
    ["α", "ᾰ", "ᾱ"],                      # no length mark, breve, macron
    ["ἄ", "ᾰ̓́", "ᾱ̓́"],                     # length after breathing and accent
    ["α", "α^", "α_"],                    # grc-utils markup as breve and macron
    ["ι", "ϊ", "ΐ"],
    ["α", "ᾳ"],                           # iota subscript
    ["ὀ", "ὁ", "ὄς", "ὅς"],
    ["λόγος", "Λόγος"],                   # lower case before upper case
    ["ε", "ϝ", "ζ"], ["η", "ͱ", "θ"], ["π", "ϻ", "ϙ", "ρ"], ["ω", "ϡ", "ϸ"],
])
def test_order(ordered):
    assert sort_grc(list(reversed(ordered))) == ordered


@pytest.mark.parametrize("a, b", [
    ("ὁδός", "ὁδόσ"), ("ὁδός", "ὁδόϲ"), ("ὁδός", "ὉΔΌΣ".lower()),
    ("ά", "ά"),                    # oxia = tonos
    ("ᾳ", "αͺ"),                        # spacing ypogegrammeni
    ("ϐ", "β"), ("ϑ", "θ"), ("ϕ", "φ"), ("ϖ", "π"), ("ϰ", "κ"), ("ϱ", "ρ"), ("ϵ", "ε"),
    ("ϟ", "ϙ"), ("ͷ", "ϝ"), ("ͳ", "ϡ"), ("ϛ", "στ"), ("ϗ", "και"),
])
def test_equivalent_letters(a, b):
    assert sort_key(a)[:2] == sort_key(b)[:2]


@pytest.mark.parametrize("char", GREEK)
def test_every_greek_character(char):
    key = sort_key(char)
    assert sort_key(ud.normalize("NFD", char))[:3] == key[:3]   # decomposed input sorts the same
    for base, _ in _clusters(char):                             # every letter has a place
        letter = _EQUIVALENT.get(base.lower(), base.lower())
        assert letter in ALPHABET or letter in _LIGATURES, (char, ud.name(char))


def test_sorting_all_greek_is_total_and_stable():
    once = sort_grc(GREEK)
    assert sort_grc(list(reversed(GREEK))) == once
