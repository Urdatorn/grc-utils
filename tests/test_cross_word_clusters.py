'''
A consonant cluster that meets a word boundary is divided as inside a word: one consonant
closes the preceding syllable, the rest begin the next. When the preceding word already
ends in a consonant, that consonant closes the syllable and the whole word-initial cluster
begins the next one (it used to be split: λέων φ|ρίξειε). U+1FBD (᾽) is an elision mark.
'''
import pytest
from grc_utils import syllabifier


@pytest.mark.parametrize("text, expected", [
    ("λέων φρίξειε", ["λέ", "ων ", "φρίξ", "ει", "ε"]),
    ("Ζεὺς βρέφος", ["Ζεὺς ", "βρέ", "φος"]),
    ("ἐν πρύμνῃ", ["ἐν ", "πρύμ", "νῃ"]),
    ("ἄνθρωπος. Πρῶτον", ["ἄν", "θρω", "πος. ", "Πρῶ", "τον"]),
    # unchanged: one consonant closes the syllable
    ("καὶ στεροπὴν", ["καὶ σ", "τε", "ρο", "πὴν"]),
    ("θεά, Κρονίδαο", ["θε", "ά, Κ", "ρο", "νί", "δα", "ο"]),
    ("ἄνδρα", ["ἄν", "δρα"]),
    ("θην, ψαμ", ["θην, ", "ψαμ"]),
    ("ἐκ πυρὸς", ["ἐκ ", "πυ", "ρὸς"]),
    # ᾽ (U+1FBD) as an apostrophe: the elided consonant begins the next syllable
    ("Εὖθ᾽ ὑπὸ", ["Εὖ", "θ᾽ ὑ", "πὸ"]),
    ("ἄλλους θ᾽ ὡς", ["ἄλ", "λους ", "θ᾽ ὡς"]),
])
def test_cross_word_clusters(text, expected):
    assert syllabifier(text) == expected
    assert "".join(syllabifier(text)) == text
