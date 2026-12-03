'''
Pilot alphabetical sort for polytonic Greek.

Words are ordered by the Greek alphabet, ignoring diacritics and case. Only words with the
same letters are then told apart by their diacritics, compared letter by letter from the
start of the word: first the breathing (none, lenis, asper), then the accent (none, acute,
circumflex, grave), then the length (none, breve, macron), then the diaeresis and the iota
subscript. Lower case goes before upper case. Anything that is not a letter (punctuation,
spacing diacritics such as the koronis ᾽) only breaks final ties.

Any Greek Unicode works: precomposed and decomposed (NFC/NFD) forms, oxia and tonos, the
combining koronis and tone marks, the spacing ypogegrammeni ͺ, the symbol variants
ϐ ϑ ϒ ϕ ϖ ϰ ϱ ϵ ϴ ϼ, final, lunate, reversed and dotted sigma (ς ϲ Ϲ ͻ ͼ ͽ = σ), and the archaic and epigraphic letters
in their old places: ϝ ͷ (digamma) after ε, ͱ (heta) after η, ϳ (yot) after ι, ϻ (san)
after π, ϙ ϟ (koppa) after ϻ, ϡ ͳ (sampi) after ω, then ϸ (sho). The ligatures ϛ (stigma)
and ϗ (kai) sort as στ and και. grc-utils' length markup ^ and _ after a letter counts as
breve and macron.

>>> sort_grc(['ὦ', 'ὥ', 'ὤ', 'ὧ', 'ὢ', 'ὣ', 'ὠ', 'ὡ'])
['ὠ', 'ὤ', 'ὦ', 'ὢ', 'ὡ', 'ὥ', 'ὧ', 'ὣ']
>>> sort_grc(['ψυχή', 'ἄλογος', 'Ζεύς', 'λόγος', 'ἀγαθός', 'ζῷον', 'ὦ'])
['ἀγαθός', 'ἄλογος', 'Ζεύς', 'ζῷον', 'λόγος', 'ψυχή', 'ὦ']
>>> sort_grc(['ᾱ', 'ᾰ', 'α'])
['α', 'ᾰ', 'ᾱ']
'''

import unicodedata

ALPHABET = 'αβγδεϝζηͱθιϳκλμνξοπϻϙρστυφχψωϡϸ'
_EQUIVALENT = {
    'ς': 'σ', 'ϲ': 'σ',   # final and lunate sigma
    'ͻ': 'σ', 'ͼ': 'σ', 'ͽ': 'σ',  # reversed and dotted lunate sigma (editorial signs)
    'ϼ': 'ρ',             # rho with stroke
    'ͷ': 'ϝ',             # Pamphylian digamma
    'ϟ': 'ϙ',             # koppa (later form)
    'ͳ': 'ϡ',             # archaic sampi
}
_LIGATURES = {'ϛ': 'στ', 'ϗ': 'και'}  # stigma, kai

_BREATHING = {'̓': 1, '҆': 1,                  # lenis (also Cyrillic psili pneumata)
              '̔': 2, '҅': 2}                  # asper
_ACCENT = {'́': 1,                                  # acute (tonos, oxia)
           '͂': 2, '̃': 2, '̑': 2,        # circumflex (perispomeni, tilde, inverted breve)
           '̀': 3}                                  # grave
_LENGTH = {'̆': 1, '̄': 2}                     # breve, macron
DIAERESIS, SUBSCRIPT = '̈', 'ͅ'
_MARKUP = {'^': '̆', '_': '̄'}                 # grc-utils length markup


def _clusters(word):
    '''Letters with the marks that belong to them, as (base letter, marks) pairs.'''
    text = unicodedata.normalize('NFKD', word.replace('ͺ', SUBSCRIPT))
    clusters, attached = [], False
    for ch in text:
        category = unicodedata.category(ch)
        if category in ('Lu', 'Ll', 'Lt', 'Lo'):
            clusters.append((ch, []))
            attached = True
        elif attached and category.startswith('M'):
            clusters[-1][1].append(ch)
        elif attached and ch in _MARKUP:
            clusters[-1][1].append(_MARKUP[ch])
        else:
            attached = False  # marks after a space or punctuation belong to no letter
    return clusters


def _letter_keys(base, marks):
    upper = int(base != base.lower())
    lower = base.lower()
    lower = _EQUIVALENT.get(lower, lower)
    marks = set(marks)
    diacritics = (
        max((_BREATHING.get(m, 0) for m in marks), default=0),
        max((_ACCENT.get(m, 0) for m in marks), default=0),
        max((_LENGTH.get(m, 0) for m in marks), default=0),
        int(DIAERESIS in marks),
        int(SUBSCRIPT in marks),
    )
    letters = _LIGATURES.get(lower, lower)
    keys = []
    for i, letter in enumerate(letters):
        letter = _EQUIVALENT.get(letter, letter)
        primary = ALPHABET.index(letter) if letter in ALPHABET else len(ALPHABET) + ord(letter)
        keys.append((primary, diacritics if i == 0 else (0, 0, 0, 0, 0), upper))
    return keys


def sort_key(word):
    '''
    A key for sorted(): alphabet first, then diacritics, then case, letter by letter.

    >>> sort_key('ἄ') < sort_key('ἆ') < sort_key('ἂ') < sort_key('ἁ')
    True
    >>> sorted(['β', 'ά', 'α'], key=sort_key)
    ['α', 'ά', 'β']
    '''
    keys = [k for base, marks in _clusters(word) for k in _letter_keys(base, marks)]
    return (
        tuple(k[0] for k in keys),
        tuple(k[1] for k in keys),
        tuple(k[2] for k in keys),
        unicodedata.normalize('NFC', word),
        word,
    )


def sort_grc(words, reverse=False):
    '''
    Sorts polytonic Greek words alphabetically; see the module docstring for the order.

    >>> sort_grc(['γάλα', 'βοῦς', 'ἄλφα'])
    ['ἄλφα', 'βοῦς', 'γάλα']
    '''
    return sorted(words, key=sort_key, reverse=reverse)
