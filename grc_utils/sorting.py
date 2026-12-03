'''
Pilot alphabetical sort for polytonic Greek.

Words are ordered by the Greek alphabet, ignoring diacritics and case (final ς and lunate
ϲ count as σ; the archaic ϝ, ϙ and ϡ stand in their old places). Only words with the same
letters are then told apart by their diacritics, compared letter by letter from the start
of the word: first the breathing (none, lenis, asper), then the accent (none, acute,
circumflex, grave), then the other marks (diaeresis, iota subscript, macron, breve).
Lower case goes before upper case. Characters that are not letters (punctuation, ^ and _
markup) only break final ties.

>>> sort_grc(['ὦ', 'ὥ', 'ὤ', 'ὧ', 'ὢ', 'ὣ', 'ὠ', 'ὡ'])
['ὠ', 'ὤ', 'ὦ', 'ὢ', 'ὡ', 'ὥ', 'ὧ', 'ὣ']
>>> sort_grc(['ψυχή', 'ἄλογος', 'Ζεύς', 'λόγος', 'ἀγαθός', 'ζῷον', 'ὦ'])
['ἀγαθός', 'ἄλογος', 'Ζεύς', 'ζῷον', 'λόγος', 'ψυχή', 'ὦ']
>>> sort_grc(['ὅς', 'ὁ', 'ὄς', 'ὀ'])
['ὀ', 'ὁ', 'ὄς', 'ὅς']
'''

import unicodedata

ALPHABET = 'αβγδεϝζηθικλμνξοπϙρστυφχψωϡ'
_EQUIVALENT = {'ς': 'σ', 'ϲ': 'σ'}  # final and lunate sigma

LENIS, ASPER = '̓', '̔'
ACUTE, CIRCUMFLEX, GRAVE = '́', '͂', '̀'
OTHER_MARKS = ('̈', 'ͅ', '̄', '̆')  # diaeresis, iota subscript, macron, breve

_BREATHING_RANK = {LENIS: 1, ASPER: 2}
_ACCENT_RANK = {ACUTE: 1, CIRCUMFLEX: 2, GRAVE: 3}


def _letter_key(char):
    decomposed = unicodedata.normalize('NFD', char)
    base, marks = decomposed[0], decomposed[1:]
    lower = base.lower()
    lower = _EQUIVALENT.get(lower, lower)
    primary = ALPHABET.index(lower) if lower in ALPHABET else len(ALPHABET) + ord(lower)
    breathing = max((_BREATHING_RANK.get(m, 0) for m in marks), default=0)
    accent = max((_ACCENT_RANK.get(m, 0) for m in marks), default=0)
    other = tuple(int(m in marks) for m in OTHER_MARKS)
    upper = int(base != base.lower())
    return primary, (breathing, accent) + other, upper


def sort_key(word):
    '''
    A key for sorted(): alphabet first, then diacritics, then case, letter by letter.

    >>> sort_key('ἄ') < sort_key('ἆ') < sort_key('ἂ') < sort_key('ἁ')
    True
    >>> sorted(['β', 'ά', 'α'], key=sort_key)
    ['α', 'ά', 'β']
    '''
    letters = [c for c in unicodedata.normalize('NFC', word) if unicodedata.category(c).startswith('L')]
    keys = [_letter_key(c) for c in letters]
    return (
        tuple(k[0] for k in keys),
        tuple(k[1] for k in keys),
        tuple(k[2] for k in keys),
        word,
    )


def sort_grc(words, reverse=False):
    '''
    Sorts polytonic Greek words alphabetically; see the module docstring for the order.

    >>> sort_grc(['γάλα', 'βοῦς', 'ἄλφα'])
    ['ἄλφα', 'βοῦς', 'γάλα']
    '''
    return sorted(words, key=sort_key, reverse=reverse)
