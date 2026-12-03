# Ancient Greek NLP utilities

## Modules

- `clitics`
  - `get_accent`
  - `is_enclitic`
  - `is_proclitic`
  - `remove_accents`
- `consonants`
  - `liquida`
  - `muta`
- `dichrona`
  - `DICHRONA`
- `filter_dichrona`
  - `colour_dichrona_in_open_syllables`
  - `count_ambiguous_dichrona_in_open_syllables`
  - `count_dichrona_in_open_syllables`
  - `has_ambiguous_dichrona`
  - `has_ambiguous_dichrona_in_open_syllables`
  - `has_iota_adscriptum`
  - `has_iota_subscriptum`
  - `is_diphthong`
  - `long_acute`
  - `macronization_stats`
  - `make_only_greek`
  - `paroxytone`
  - `paroxytone_long_penultima_with_dichronon_only_in_ultima`
  - `paroxytone_short_ultima_with_dichronon_only_in_penultima`
  - `penultima`
  - `proparoxytone`
  - `proparoxytone_with_dichronon_only_in_ultima`
  - `properispomenon`
  - `properispomenon_with_dichronon_only_in_ultima`
  - `short_vowel`
  - `ultima`
  - `word_with_real_dichrona`
- `grc_numerals`
  - `is_greek_numeral`
- `letter_case`
  - `lower_grc`
  - `upper_grc`
- `macrons_map`
  - `macrons_map`
- `sorting`
  - `sort_grc`
  - `sort_key`
- `syllabification`
  - `definitive_syllables`
  - `divide_into_elements`
  - `final_reshuffle`
  - `is_consonant`
  - `is_vowel`
  - `reshuffle_consonants`
  - `syllabifier`
  - `syllabify`
- `utils`
  - `base`
  - `compose`
  - `contains_greek`
  - `no_macrons`
  - `normalize_word`
  - `only_bases`
  - `oxia_to_tonos`
- `vowels`
  - `vowel`
- `vowels_long`
  - `long_set`
- `vowels_short`
  - `short_set`
- `weight`
  - `heavy`
  - `is_open_syllable_in_word_in_synapheia`
  - `open_syllable_in_word`

## Tests

```sh
pip install -e . pytest
pytest            # unit tests and doctests
pytest --norma    # also syllabifies the syllabify task of Norma (needs huggingface_hub)
```

## License

MIT (see `LICENSE`). `clitics.py` is adapted from Anna Conser's [greek_scansion](https://github.com/aconser/greek_scansion) (MIT).

The original syllabifier was written by Eric Cullhed; Albin Thörn Cleland has made it more robust for Unicode and fixed bugs.

© Albin Thörn Cleland, PhD student at Lunds universitet, Sweden.
