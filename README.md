# Ancient Greek NLP utilities

A bunch of NLP tools in Python for `grc` not available elsewhere. Examples:

- standard .lower() and .upper() do *not* work for `grc`, but my `lower_grc` and `upper_grc` do.
- `no_macrons`: removes unicode vowel-length diacritics (longa and brevia) in a way that keeps all other diacritics intact.
- `syllabifier`: divides text into syllables, in verse (`mode='verse'`, the default: consonants are resyllabified across all punctuation) or prose (`mode='prose'`: not across a full stop, ano teleia, question mark or quotation mark).

## Tests

```sh
pip install -e . pytest
pytest            # unit tests and doctests
pytest --norma    # also syllabifies the syllabify task of Norma (needs huggingface_hub)
```

## License

MIT (see `LICENSE`). `clitics.py` is adapted from Anna Conser's [greek_scansion](https://github.com/aconser/greek_scansion) (MIT).

© Albin Thörn Cleland, PhD student at Lunds universitet, Sweden.
