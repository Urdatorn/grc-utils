'''
grc_utils.syllabifier: documented behaviour, former bugs, and round-trip stress snippets.
See test_syllabifier_modes.py for the verse and prose modes.
'''
import unicodedata as ud

import pytest

import grc_utils as g
from grc_utils import syllabifier


@pytest.mark.parametrize("text, expected", [
    ("πατρός", ["πατ", "ρός"]),                 # muta cum liquida heterosyllabic by design
    ("ἄμμι", ["ἄμ", "μι"]),
    ("δεινῆι", ["δει", "νῆι"]),                  # adscript
    ("ἄνθρωπος", ["ἄν", "θρω", "πος"]),
    ("Ἀτρεΐδαι", ["Ἀτ", "ρε", "ΐ", "δαι"]),       # diaeresis blocks the diphthong
    ("Οὔκουν", ["Οὔ", "κουν"]),                  # capital diphthong
    ("μῆνιν ἄειδε θεὰ", ["μῆ", "νι", "ν ἄ", "ει", "δε ", "θε", "ὰ"]),  # synapheia
    ("ἀλλ' αὐτὸς", ["ἀλ", "λ' αὐ", "τὸς"]),       # elision
    ("Φέρ’ ἴδω", ["Φέ", "ρ’ ἴ", "δω"]),           # elision with a typographic apostrophe
    ("τοῖος, ἀλλ", ["τοῖ", "ο", "ς, ἀλλ"]),
    ("τοῖος· ἀλλ", ["τοῖ", "ο", "ς· ἀλλ"]),       # middle dot U+00B7
    ("τοῖος· ἀλλ", ["τοῖ", "ο", "ς· ἀλλ"]),       # ano teleia U+0387
    ("· πατρός", ["· πατ", "ρός"]),               # leading punctuation
    ("«ἄνδρα»", ["«ἄν", "δρα»"]),
    ("(ἄνδρα)", ["(ἄν", "δρα)"]),
    ("ἐϲθλόϲ", ["ἐϲ", "θλόϲ"]),                  # lunate sigma
])
def test_known_syllabifications(text, expected):
    assert syllabifier(text) == expected


@pytest.mark.parametrize("text, expected", [
    ("ἄψα", ["ἄψ", "α"]),                         # between vowels: closes the preceding syllable
    ("λέξις", ["λέξ", "ις"]),
    ("ὁ ψαλμός", ["ὁ ψ", "αλ", "μός"]),           # also across a word boundary
    ("πέμψω", ["πέμ", "ψω"]),                     # after a consonant: begins the next syllable
    ("θην ψαμ", ["θην ", "ψαμ"]),                 # also across a word boundary
    ("θην, ψαμ", ["θην, ", "ψαμ"]),
    ("φόρμιγξ, Ἀπόλλωνος", ["φόρ", "μιγ", "ξ, Ἀ", "πόλ", "λω", "νος"]),  # the comma stays after ξ
])
def test_double_consonants(text, expected):
    assert syllabifier(text) == expected


STRESS = [  # whatever the split, nothing may be lost or moved
    "μῆνιν ἄειδε θεὰ Πηληϊάδεω Ἀχιλῆος",                         # Homer, diaeresis
    "ἄριστον μὲν ὕδωρ, ὁ δὲ χρυσὸς αἰθόμενον πῦρ",                # Pindar
    "κἀγὼ τἀγαθὰ χὠ πρίων· ταὐτὸ δ' οὐχί;",                        # crasis, elision, ano teleia
    "τί φῄς; ἔφη",                                                 # Greek question mark U+037E
    "ἃ δ’ ὠδυνήθην, ψαμμακοσιογάργαρα.",                           # typographic apostrophe
    "«τί φῄς;» ἔφη (ὡς ἔοικε) — καὶ ἀπῆλθεν…",                    # quotes, brackets, dashes
    "φόρμιγξ, Ἀπόλλωνος",                                          # double consonant before a comma
    "ὁ δὲ ϲοφὸϲ ἔϲτιν ἐν τῇ πόλει",                                 # lunate sigma (OCR)
    "ἐπεὶ οὐδὲ Κλεομένης,\nὃς αὐτὴν κατέσχε πρῶτος,",              # newline
    "βα^σι^λεύ_ς ἀ_νὴρ",                                            # length markup
    ud.normalize("NFD", "ἀνδρὸς ἀρίστου"),                         # decomposed input
    "άέή όξεία",           # oxia code points
    "— ὦ ἄνθρωπε. ",                                                # leading dash, trailing space
    "ϝάναξ", "   ", "123", "abc def",                               # digamma, degenerate input
]


@pytest.mark.parametrize("mode", ["verse", "prose"])
@pytest.mark.parametrize("text", STRESS)
def test_round_trip(text, mode):
    # documented contract: the joined output equals the normalized input
    assert "".join(syllabifier(text, mode=mode)) == g.normalize_word(text)


@pytest.mark.parametrize("text", STRESS)
def test_every_greek_syllable_has_a_vowel(text):
    for syl in syllabifier(text):
        letters = [c for c in syl if c.isalpha()]
        if letters and any(ud.name(c, "").startswith("GREEK") for c in letters):
            assert any(g.vowel(c) for c in letters), (syl, syllabifier(text))


def test_empty_input():
    assert syllabifier("") is None
