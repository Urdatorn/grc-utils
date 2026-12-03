import pytest

from grc_utils import sort_grc, sort_key


def test_alphabet_before_diacritics():
    assert sort_grc(["ὦ", "ἄλφα", "βῆτα", "Ζεύς", "ζῷον", "ἀγαθός"]) == ["ἀγαθός", "ἄλφα", "βῆτα", "Ζεύς", "ζῷον", "ὦ"]


@pytest.mark.parametrize("ordered", [
    ["α", "ά", "ᾶ", "ὰ"],                 # no accent, acute, circumflex, grave
    ["ἀ", "ἁ"],                           # lenis before asper
    ["ἄ", "ἆ", "ἂ", "ἅ", "ἇ", "ἃ"],       # breathing first, then accent
    ["ὀ", "ὁ", "ὄς", "ὅς"],
    ["λόγος", "Λόγος"],                   # lower case before upper case
])
def test_diacritic_order(ordered):
    assert sort_grc(list(reversed(ordered))) == ordered


def test_sigma_variants_are_equal():
    assert sort_key("ὁδός")[0] == sort_key("ὁδόσ")[0] == sort_key("ὁδόϲ")[0]


def test_oxia_equals_tonos():
    assert sort_key("ά")[:3] == sort_key("ά")[:3]
