'''
divides the greek into syllables (adapted from DionysiusRecomposed)

1) all double consonants and mutae-cum-liquidae are treated as closed (made for tragedy), i.e.
a double consonant between vowels closes the preceding syllable, and after a consonant it
begins the next one, also across a word boundary:
>>> syllabifier('ἄψα')
['ἄψ', 'α']
>>> syllabifier('θην, ψαμ')
['θην, ', 'ψαμ']
>>> syllabifier('πατρός')
['πατ', 'ρός']
>>> syllabifier('ἄμμι')
['ἄμ', 'μι']

2) handles adscripts, e.g.
>>> syllabifier('δεινῆι')
['δει', 'νῆι']

3) mode='verse' (default) resyllabifies across all punctuation (synapheia), while
mode='prose' does not across a pause (full stop, ano teleia, question mark, quotation mark):
>>> syllabifier('λέξις· ὁ δὲ')
['λέξ', 'ι', 'ς· ὁ ', 'δὲ']
>>> syllabifier('λέξις· ὁ δὲ', mode='prose')
['λέξ', 'ις· ', 'ὁ ', 'δὲ']

(The middle dot used to block resyllabification in both, since the punctuation class was a
raw string in which '\\u00b7' was not the character.)

This script is extremely good and well tested, but a few bugs remain. 
The goal is to keep punctuation as "second class citizens" that always attach to previous alphabet chars 
and that we have the sanity check that the joined output should always be the same as the input.

NOTE requires corpus normalized to not include the oxia variants of άέήίόύώ, only tonos
NOTE since wiktionary has macrons, I added vowels with macra and brevia from macrons_map.py

TODO Add option for comic homosyllabic mutae cum liquidae.
TODO 27/3 -25 I'm getting some shitty split diphthongs like: [(-4, 'δα'), (-3, 'ρε'), (-2, 'ῖ'), (-1, 'ος')]
'''

import re
import unicodedata

from .letter_case import VOWELS_LOWER_TO_UPPER
from .macrons_map import macrons_map
from .utils import normalize_word
from .vowels import vowel

SHORT = '̆'
LONG = '̄'

# Punctuation that may stand between syllables. A word-final consonant is carried over it
# to a following vowel-initial word, unless (in prose) it contains one of PAUSES.
# NB: a plain string, not a raw string: in r"""...""" the escapes \u0387 \u037e \u00b7 were
# six literal characters each, so the middle dot and ano teleia were never recognized.
QUOTATION_MARKS = '"“”„‟‘‚«»‹›'  # not ’ ' ʼ ᾿, which mark elision
PUNCTUATION = "'’ʼ᾿᾽\u0387\u037e\u00b7.,!?;:()[]{}<>-—–…\n†×⏑⏓" + QUOTATION_MARKS
# In prose, a full stop, ano teleia (middle dot), question mark (;) or quotation mark marks a
# pause, across which consonants are not resyllabified.
PAUSES = ".…\u0387\u00b7;\u037e" + QUOTATION_MARKS
OPENING_QUOTATION_MARKS = '“„‘‚«‹'
MODES = ('verse', 'prose')

# ============================
# Prepare Character Patterns
# ============================

macronized_vowels = list(macrons_map.keys())  # Contains both upper and lower case vowels with macrons
unmacronized_vowels = list('αεηιουωἀἁἐἑἠἡἰἱὀὁὐὑὠὡάὰέὲήὴόὸίὶὺύώὼ'
                          'ἄἅἔἕὄὅὂὃἤἥἴἵὔὕὤὥἂἃἒἓἢἣἲἳὒὓὢὣ'
                          'ᾶῆῖῦῶἇἆἦἧἶἷὖὗὦὧϋϊΐῒϋῢΰῗῧ')

# Combine initial vowel sets and expand with uppercase forms
initial_vowels = set(macronized_vowels + unmacronized_vowels)
all_vowels_expanded = set()
for char in initial_vowels:
    all_vowels_expanded.add(char)
    if char in VOWELS_LOWER_TO_UPPER:
        all_vowels_expanded.add(VOWELS_LOWER_TO_UPPER[char])
all_vowels = '(' + '|'.join(re.escape(char) for char in all_vowels_expanded) + ')' + f'[{SHORT}{LONG}]?'

#   - NB: regexes of several combining characters together like '\u03B1\u0306' and '\u0391\u0306' must use alternation, i.e. ( | )
patterns = {
    'diphth_y': r'(α|ε|η|ο|Α|Ε|Η|Ο)(ὐ|ὔ|υ|ὑ|ύ|ὖ|ῦ|ὕ|ὗ|ὺ|ὒ|ὓ)',
    'diphth_i': r'(α|ε|υ|ο|Α|Ε|Υ|Ο)(ἰ|ί|ι|ῖ|ἴ|ἶ|ἵ|ἱ|ἷ|ὶ|ἲ|ἳ)',
    'adscr_i': r'(α_|η|ω|ἀ|ἠ|ὠ|ἁ|ἡ|ὡ|ά|ή|ώ|ὰ|ὴ|ὼ|ᾶ|ῆ|ῶ|ὤ|ὥ|ὢ|ὣ|ἄ|ἅ|ἂ|ἃ|ἤ|ἥ|ἣ|ἢ|ἦ|ἧ|ἆ|ἇ|ὧ|ὦ)(ι)', # 'αι' can be dipth or adscr. since diph is commoner, we default to that
    'subscr_i': r'[ᾄᾂᾆᾀᾅᾃᾇᾁᾴᾲᾷᾳᾔᾒᾖᾐᾕᾓᾗᾑῄῂῃῇᾤᾢᾦᾠᾥᾣᾧᾡῴῲῷῳ]', # note [] for single chars. 36 chars
    'stops': r'[ϝβγδθκπτφχϜΒΓΔΘΚΠΤΦΧ]',
    'liquids': r'[λρῤῥΛῬ]',
    'nasals': r'[μνΜΝ]',
    'double_cons': r'[ζξψΖΞΨ]',
    'sibilants': r'[σςΣϲϹ]',  # incl. lunate sigma
    'vowels': all_vowels
}

# ============================
# Auxiliary Functions
# ============================

def divide_into_elements(text):
    '''
    Draws on the patterns dictionary to divide the text into elements.
    Keeps markup characters (^ and _) with their preceding character.
    Also keeps combining diacritics with their base characters.
    Attaches any Greek punctuation at the very start of the string
    to the first syllable instead of storing it separately.
    '''
    # First decompose the text to handle combining diacritics properly
    decomposed = unicodedata.normalize('NFD', text)
    # NFD (like NFC) turns the Greek question mark U+037E into ASCII ';'; restore it, as
    # utils.normalize_word does, so that the output joins back to the normalized input
    decomposed = decomposed.replace(';', '\u037e')
    
    elements = []
    i = 0
    greek_punctuation = r"""[‘’'᾿᾽ʼ\u0387\u037e\u00b7.,!?;:"()\[\]\{\}<>\-—…\n«»†×⏑⏓–]"""

    # --- NEW: capture all leading punctuation and hold it in a buffer
    leading_punct = ""
    while i < len(decomposed) and re.match(greek_punctuation, decomposed[i]):
        leading_punct += decomposed[i]
        i += 1

    while i < len(decomposed):
        # If we're at a base character, collect all its combining marks
        if unicodedata.category(decomposed[i]).startswith('L'):
            # Get the base character
            base_char = decomposed[i]
            i += 1
            # Collect all combining marks
            combining_marks = ''
            while i < len(decomposed) and unicodedata.category(decomposed[i]).startswith('M'):
                combining_marks += decomposed[i]
                i += 1
            
            # Try to match the recomposed character (base + combining marks)
            recomposed = unicodedata.normalize('NFC', base_char + combining_marks)
            matched = False
            for pattern in patterns.values():
                match = re.match(pattern, recomposed)
                if match:
                    matched = True
                    element = recomposed
                    # Attach any buffered leading punctuation to this *first* element
                    if leading_punct:
                        element = leading_punct + element
                        leading_punct = ""  # clear buffer
                    
                    # Check for markup after the matched element
                    if i < len(decomposed) and decomposed[i] in '^_ ':
                        element += decomposed[i]
                        i += 1
                    elements.append(element)
                    break
            
            if not matched:
                element = recomposed
                if leading_punct:
                    element = leading_punct + element
                    leading_punct = ""
                elements.append(element)
        
        # Check for Greek punctuation
        elif re.match(greek_punctuation, decomposed[i]):
            # If we have punctuation, attach to previous element
            if elements:
                elements[-1] += decomposed[i]
            else:
                # If no element yet, keep buffering as "leading"
                leading_punct += decomposed[i]
            i += 1
        
        # Handle spaces or markup characters
        elif decomposed[i] in '^_ ':
            if elements:
                elements[-1] += decomposed[i]
            else:
                # Still no element, attach to leading_punct
                leading_punct += decomposed[i]
            i += 1
        else:
            if not unicodedata.category(decomposed[i]).startswith('M'):
                element = decomposed[i]
                if leading_punct:
                    element = leading_punct + element
                    leading_punct = ""
                elements.append(element)
            i += 1

    return elements

def is_vowel(element):
    # Strip markup characters for pattern matching
    clean_element = element.replace('^', '').replace('_', '')
    return any(re.match(patterns[vowel_type], clean_element) for vowel_type in ['vowels', 'diphth_y', 'diphth_i', 'adscr_i', 'subscr_i'])

def is_consonant(element):
    # Strip markup characters for pattern matching
    clean_element = element.replace('^', '').replace('_', '')
    return any(re.match(patterns[consonant_type], clean_element) for consonant_type in ['stops', 'liquids', 'nasals', 'double_cons', 'sibilants'])

def syllabify(divided_text):
    '''
    This version looks ahead and if there is a vowel in the next element,
    it checks if it can form a diphthong with the current element that matches any of the four patterns.
    Thus we can syllabify e.g. 'Δα', 'ρεῖ', 'ος'.
    '''
    elements = divided_text.split('⋮')
    syllables = []
    current_syllable = ''
    i = 0
    while i < len(elements):
        element = elements[i]
        if is_vowel(element):
            # Check if this vowel can form a diphthong with the next element
            if i + 1 < len(elements) and is_vowel(elements[i + 1]):
                potential_diphthong = element + elements[i + 1]
                # Strip markup characters for pattern matching but preserve them in the result
                clean_element = element.replace('^', '').replace('_', '')
                clean_next = elements[i + 1].replace('^', '').replace('_', '')
                clean_diphthong = clean_element + clean_next
                
                if (re.match(patterns['diphth_y'], clean_diphthong) or 
                    re.match(patterns['diphth_i'], clean_diphthong) or
                    re.match(patterns['adscr_i'], clean_diphthong)):
                    # Combine into a diphthong
                    if current_syllable:
                        syllables.append(current_syllable)
                        current_syllable = ''
                    current_syllable = potential_diphthong
                    i += 2  # Skip the next element since it's part of the diphthong
                    continue
            # If no diphthong, treat as a standalone vowel
            if current_syllable:
                syllables.append(current_syllable)
                current_syllable = ''
            current_syllable = element
            i += 1
        else:
            # Add non-vowel elements to the current syllable
            current_syllable += element
            i += 1
    if current_syllable:
        syllables.append(current_syllable)

    syllables = [syl for syl in syllables if syl]  # UPDATE: Remove if not a real syllable (had errors here from Pindar)
    #syllables = [syl for syl in syllables if any(is_vowel(char) for char in syl)]  # UPDATE: Remove if not a real syllable (had errors here from Pindar)
    return syllables

def reshuffle_consonants(syllables):
    '''
    Reshuffles consonants between syllables.
    Now properly handles spaces and punctuation at syllable boundaries.
    '''
    syllables = [syl for syl in syllables if syl]
    
    reshuffled_syllables = []
    carry_over = ''

    for i in range(len(syllables)):
        syllable = syllables[i]

        # Separate any trailing whitespace or punctuation
        trailing_chars = ''
        while syllable and (syllable[-1].isspace() or syllable[-1] in PUNCTUATION):
            trailing_chars = syllable[-1] + trailing_chars
            syllable = syllable[:-1]

        # Handle start of line cases
        if syllable:
            if i == 0 and not is_vowel(syllable[0]):
                vowel_index = next((index for index, char in enumerate(syllable) if is_vowel(char)), len(syllable))
                reshuffled_syllables.append(syllable[:vowel_index] + trailing_chars)
                carry_over = syllable[vowel_index:]
                continue
        else:
            reshuffled_syllables.append(trailing_chars)
            continue

        # Prepend carry_over if present
        syllable = carry_over + syllable
        carry_over = ''

        # Handle syllable ending
        if i < len(syllables) - 1 and is_consonant(syllable[-1]):
            next_syllable = syllables[i + 1].rstrip()  # ignore trailing space in peek
            if is_vowel(next_syllable[0]):
                # Check if the last character is a double consonant
                if re.match(patterns['double_cons'], syllable[-1]):
                    carry_over = ''
                else:
                    carry_over = syllable[-1] + trailing_chars  # Move trailing chars with the consonant
                    trailing_chars = ''  # Clear trailing chars since they've been added to carry_over
                    syllable = syllable[:-1]
            else:
                # Complex case: multiple consonants at end
                consonant_cluster = ''.join(filter(is_consonant, syllable))
                if len(consonant_cluster) > 1:
                    carry_over = consonant_cluster[1:] + trailing_chars
                    trailing_chars = ''  # Clear trailing chars
                    syllable = syllable.replace(consonant_cluster, consonant_cluster[0], 1)

        reshuffled_syllables.append(syllable + trailing_chars)

    # Add any remaining carry_over to the last syllable
    if carry_over:
        reshuffled_syllables[-1] = reshuffled_syllables[-1] + carry_over

    return reshuffled_syllables

def final_reshuffle(reshuffled_syllables):
    '''
    Divides consonant clusters left at the end of a syllable: all but the first consonant
    begin the next syllable. A double consonant (ζ ξ ψ) after a consonant of the previous
    word likewise begins the next syllable (θην, | ψαμ), while between vowels it stays and
    closes the preceding syllable (ἄψ | α). Punctuation and spaces after the moved
    consonants move with them, so that the text order is kept.
    '''
    final_syllables = []

    for i, syllable in enumerate(reshuffled_syllables):
        # Separate any trailing whitespace or punctuation
        trailing_chars = ''
        original_syllable = syllable
        while syllable and (syllable[-1].isspace() or syllable[-1] in PUNCTUATION):
            trailing_chars = syllable[-1] + trailing_chars
            syllable = syllable[:-1]

        split_index = 0
        if syllable and i < len(reshuffled_syllables) - 1 and is_consonant(syllable[-1]):
            # Count how many consonants are at the end
            consonant_count = 0
            while consonant_count < len(syllable) and is_consonant(syllable[-(consonant_count + 1)]):
                consonant_count += 1
            # a word-final consonant may stand before them, across a word boundary
            # (λέων φρίξειε): skip the spaces and punctuation between
            j = len(syllable) - consonant_count - 1
            while j >= 0 and (syllable[j].isspace() or syllable[j] in PUNCTUATION):
                j -= 1
            across = 0 <= j < len(syllable) - consonant_count - 1 and is_consonant(syllable[j]) \
                and not re.match(patterns['double_cons'], syllable[-1])

            if across:
                # the consonant before the word boundary closes the syllable; the word-initial
                # cluster begins the next one: λέ|ων |φρίξ, Ζεὺς |βρέ
                split_index = consonant_count
            elif consonant_count > 1:
                # Leave one consonant at end of current syllable, push the rest to next
                split_index = consonant_count - 1
            elif re.match(patterns['double_cons'], syllable[-1]):
                # word-initial double consonant: does a consonant precede it across a word boundary?
                j = len(syllable) - 2
                while j >= 0 and (syllable[j].isspace() or syllable[j] in PUNCTUATION):
                    j -= 1
                if 0 <= j < len(syllable) - 2 and is_consonant(syllable[j]):
                    split_index = 1

        if split_index:
            final_syllables.append(syllable[:-split_index])
            reshuffled_syllables[i + 1] = syllable[-split_index:] + trailing_chars + reshuffled_syllables[i + 1]
        else:
            final_syllables.append(original_syllable)

    return final_syllables

def definitive_syllables(reshuffled_syllables):
    if not reshuffled_syllables:
        return reshuffled_syllables
    
    # If the first syllable is all consonants, join it with the second syllable
    if reshuffled_syllables[0] and not is_vowel(reshuffled_syllables[0][0]):
        if len(reshuffled_syllables) > 1:
            reshuffled_syllables[0] += reshuffled_syllables[1]
            reshuffled_syllables.pop(1)
    return reshuffled_syllables

# ============================
# Syllabifier
# ============================

def _pause_chunks(text):
    '''
    Splits text into chunks between which no consonant is resyllabified (prose mode):
    after a pause character (with any punctuation and whitespace that follow it), and
    before an opening quotation mark. The chunks join back to the text.
    '''
    cuts = {0, len(text)}
    for m in re.finditer(f"[{re.escape(PAUSES)}][^\\w\\s]*\\s*", text):
        if text[m.start()] in OPENING_QUOTATION_MARKS:
            cuts.add(m.start())
        else:
            cuts.add(m.end())
    cuts = sorted(cuts)
    return [text[a:b] for a, b in zip(cuts, cuts[1:]) if a < b]


def syllabifier(string, debug=False, mode='verse'):
    '''
    all double consonants and mutae-cum-liquidae are treated as closed, i.e.
    >>> syllabifier('πατρός')
    ['πατ', 'ρός']

    mode='verse' (default): synapheia throughout, i.e. a word-final consonant joins a
    following vowel-initial word across any punctuation, as if it were not there:
    >>> syllabifier('λέξις. Ὁ δὲ')
    ['λέξ', 'ι', 'ς. Ὁ ', 'δὲ']

    mode='prose': the same, except across a pause -- a full stop, ano teleia, question
    mark (;) or quotation mark -- where nothing is resyllabified (commas do not pause):
    >>> syllabifier('λέξις. Ὁ δὲ', mode='prose')
    ['λέξ', 'ις. ', 'Ὁ ', 'δὲ']

    string -> list
    '''
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}, not {mode!r}")
    if not string:
        return None
    if not any(unicodedata.category(c).startswith('L') for c in string):
        return [normalize_word(string)]  # nothing to syllabify

    if mode == 'prose':
        syllables = []
        for chunk in _pause_chunks(normalize_word(string)):
            if not any(unicodedata.category(c).startswith('L') for c in chunk):
                if syllables:
                    syllables[-1] += chunk  # punctuation only: attach to the previous syllable
                else:
                    syllables.append(chunk)
                continue
            chunk_syllables = syllabifier(chunk, debug=debug, mode='verse')
            if syllables and not any(unicodedata.category(c).startswith('L') for c in syllables[-1]):
                chunk_syllables[0] = syllables.pop() + chunk_syllables[0]
            syllables.extend(chunk_syllables)
        return syllables

    normalized_text = normalize_word(string)
    if debug:
        print(f"Normalized text: {normalized_text}")

    # Leading punctuation and spaces (e.g. «, “, —) are set aside and attached to the first
    # syllable afterwards; left in place they could merge the whole first word into one
    # syllable (['«ἄνδρα»']) or drop a space.
    k = 0
    while k < len(normalized_text) and not unicodedata.category(normalized_text[k]).startswith('L'):
        k += 1
    if 0 < k < len(normalized_text):
        syllables = syllabifier(normalized_text[k:], debug=debug, mode='verse')
        syllables[0] = normalized_text[:k] + syllables[0]
        return syllables
    divided_text = divide_into_elements(normalized_text)
    if debug:
        print(f"Divided text: {divided_text}")
    joined_text = '⋮'.join(divided_text)
    if debug:
        print(f"Joined text: {joined_text}")
    syllabified_text = syllabify(joined_text)
    if debug:
        print(f"Syllabified text: {syllabified_text}")
    reshuffled_text = reshuffle_consonants(syllabified_text)
    if debug:
        print(f"Reshuffled text: {reshuffled_text}")
    final_reshuffled_text = final_reshuffle(reshuffled_text)
    if debug:
        print(f"Final reshuffled text: {final_reshuffled_text}")
    definitive_text = definitive_syllables(final_reshuffled_text)

    # Sanity checks
    if debug:
        joined_output = "".join(definitive_text)
        if joined_output != normalized_text:
            print(f"Syllabification perverted the text: {joined_output} != {normalized_text}")

    return definitive_text
