'''Package hygiene: the package imports, and its names do not shadow or collide.'''
import importlib

import grc_utils as g


def test_package_imports():
    for name in ["clitics", "consonants", "dichrona", "filter_dichrona", "grc_numerals", "letter_case",
                 "macrons_map", "sort_grc", "syllabification", "utils", "vowels", "vowels_long",
                 "vowels_short", "weight"]:
        importlib.import_module(f"grc_utils.{name}")


def test_functions_and_modules_are_distinct():
    import grc_utils.syllabification as mod
    assert callable(g.syllabifier) and hasattr(mod, "divide_into_elements")
    assert callable(g.lower_grc) and hasattr(g.letter_case, "upper_grc")


def test_old_module_paths_still_import():
    from grc_utils.syllabifier import patterns  # noqa: F401  (module was renamed syllabification)
    from grc_utils.lower_grc import upper_grc   # noqa: F401  (module was renamed letter_case)
    assert importlib.import_module("grc_utils.syllabifier") is g.syllabification


def test_accents_is_the_vowel_set():
    from grc_utils import clitics, vowels
    assert g.ACCENTS is vowels.ACCENTS
    assert not hasattr(clitics, "ACCENTS") and clitics.COMBINING_ACCENTS == ["́", "̀", "͂"]


def test_clitics_apostrophe_is_a_string():
    from grc_utils import clitics
    assert clitics.APOSTROPHE == "ʼ"
