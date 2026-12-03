# grc_utils/__init__.py

import sys as _sys

from .clitics import *
from .consonants import *
from .dichrona import *
from .filter_dichrona import *
from .grc_numerals import *
from .letter_case import *
from .macrons_map import *
from .sort_grc import *
from .syllabification import patterns, syllabifier
from .utils import *
from .vowels_long import *
from .vowels_short import *
from .vowels import *
from .weight import *

from . import letter_case, syllabification

# The modules syllabification.py and letter_case.py used to be called syllabifier.py and
# lower_grc.py, the same names as the functions they define, so that the package attribute
# grc_utils.syllabifier (the function) shadowed the module. The old module paths still
# work for imports such as `from grc_utils.syllabifier import patterns`.
_sys.modules[__name__ + '.syllabifier'] = syllabification
_sys.modules[__name__ + '.lower_grc'] = letter_case
