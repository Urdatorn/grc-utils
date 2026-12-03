import unicodedata

from .utils import only_bases
from .vowels import vowel
from .vowels_long import long_set

def heavy(syllable):
    '''
    Input is considered in abstracto, and assuming no interplay with the following syllable.
    A syllable is heavy if it ends in a consonant or its vowel is long: η, ω, a diphthong, a
    circumflex, an iota subscript, or a dichronon marked long (macron, or followed by "_").
    Unmarked dichrona (and those marked "^") count as short.
    >>> heavy("πὶς")
    True
    >>> heavy("πή")
    True
    >>> heavy("λε")
    False
    >>> heavy("α_")
    True
    >>> heavy("ᾱ")
    True
    >>> heavy("α")
    False
    >>> heavy("τοῦ")
    True
    >>> heavy("ναι")
    True
    >>> heavy("")
    False
    '''
    marked_long = '_' in syllable
    letters = [c for c in unicodedata.normalize('NFD', syllable.replace('_', '').replace('^', ''))]
    base_form = only_bases(syllable.replace('_', '').replace('^', ''))

    if not base_form:
        return False
    if not vowel(base_form[-1]):
        return True  # closed

    marks = ''.join(c for c in letters if unicodedata.combining(c))
    if marked_long or '\u0304' in marks or '\u0342' in marks or '\u0345' in marks:
        return True  # macron, circumflex, iota subscript
    if base_form[-1].lower() in 'ηω':
        return True
    if len(base_form) > 1 and vowel(base_form[-2]):
        return True  # diphthong (a syllable has one nucleus)
    return False

def open_syllable_in_word(syllable, list_of_syllables):
    '''
    NOTE designed for words in abstracto:
    if applied word-by-word to words in synapheia like ἐλπὶς δὲ it will incorrely label -πὶς as open

    Designed to accomodate 
    - "True" for ultimae with single final consonant (i.e. open in abstracto and in hiatus), e.g. both syllables in ἰσχύς return True.
    - False for ultimae with any of the three double consonants 'ζ','ξ','ψ'.

    TODO problem with words where the ultima is identical to some earlier syllable
    '''
    syllable = syllable.replace('_', '').replace('^', '')
    base_form = only_bases(syllable)

    if not base_form:
        return False  # no letters, e.g. punctuation only
    if base_form[-1] in {'ζ','ξ','ψ'}:
        return False
    if vowel(base_form[-1]):
        return True
    if len(base_form) > 1 and list_of_syllables:
        if syllable == list_of_syllables[-1].replace('_', '').replace('^', '') and vowel(base_form[-2]):
            return True
    return False
    
def is_open_syllable_in_word_in_synapheia(syllable, list_of_syllables, next_word):
    '''
    Designed for words in verse synapheia, e.g. "ἐλπὶς ἀνθρώπου" = - u - - -
    
    >>> is_open_syllable_in_word_in_synapheia("πὶς", ["ἐλ", "πὶς"], "ἀνθρώπου")
    True
    >>> is_open_syllable_in_word_in_synapheia("πὶς", ["ἐλ", "πὶς"], "δὲ")
    False

    '''
    syllable = syllable.replace('_', '').replace('^', '')
    final_syllable = list_of_syllables[-1].replace('_', '').replace('^', '') if list_of_syllables else ''

    syll_base = only_bases(syllable)
    if not syll_base:
        return False

    if syll_base[-1] in {'ζ','ξ','ψ'}:
        return False
    
    if vowel(syll_base[-1]) or len(syll_base) == 1:
        return True

    # The only way a closed syll can be opened by synapheia
    # is if it's the ultima and the following word starts with a vowel:
    if syllable == final_syllable:
        if next_word and vowel(next_word[0]):
            return True
    return False