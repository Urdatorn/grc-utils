'''
Regression test against Norma's syllabify task (https://huggingface.co/datasets/Urdatorn/norma):
syllable boundaries only, weight ignored. Run with `pytest --norma` (needs huggingface_hub).
Verse lines follow the metre (e.g. muta cum liquida scanned light), so only a lower bound is
set there; Norma's prose lines must be reproduced exactly in prose mode (this needs the
prose syllabify fixes of Norma PR #4 on the Hub's main branch).
'''
import json
import re
import unicodedata as ud

import pytest

from grc_utils import syllabifier

PROSE = {"contracelsum", "cratylus", "enchiridion", "plutarchus", "thucydides"}
BRACKET = re.compile(r"[\[{]([^\]}]*)[\]}]")


def _base(c):
    return ud.normalize("NFD", c)[0].lower()


def boundaries(syllables):
    '''
    Letter offsets at which a new syllable begins. A double consonant after a consonant
    straddles the boundary (ψ = π + σ), so Norma's [τὴν ψ][ευ] and our τὴν | ψευ mark the same
    division: such a boundary is counted as falling before the double consonant.
    '''
    syllables = list(syllables)
    letters = [c for syl in syllables for c in syl if ud.category(c).startswith("L")]
    out, n = set(), 0
    for syl in syllables:
        k = sum(ud.category(c).startswith("L") for c in syl)
        if k:
            if n:
                double_after_consonant = n >= 2 and _base(letters[n - 1]) in "ζξψ" and _base(letters[n - 2]) not in "αεηιουω"
                out.add(n - 1 if double_after_consonant else n)
            n += k
    return out


def rows(split):
    hub = pytest.importorskip("huggingface_hub")
    path = hub.hf_hub_download("Urdatorn/norma", f"data/{split}.jsonl", repo_type="dataset")
    with open(path, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["task"] == "syllabify":
                yield r["source"], ud.normalize("NFC", r["text"])


@pytest.mark.norma
@pytest.mark.parametrize("split, min_f1", [("test", 0.955), ("validation", 0.94)])
def test_verse_boundary_f1(split, min_f1):
    tp = fp = fn = 0
    for source, line in rows(split):
        if source in PROSE:
            continue
        gold = boundaries(BRACKET.findall(line))
        pred = boundaries(syllabifier(BRACKET.sub(lambda m: m.group(1), line)))
        tp, fp, fn = tp + len(gold & pred), fp + len(pred - gold), fn + len(gold - pred)
    f1 = 2 * tp / (2 * tp + fp + fn)
    assert f1 >= min_f1, f1


@pytest.mark.norma
def test_prose_exact():
    bad = []
    for source, line in rows("test"):
        if source not in PROSE:
            continue
        pred = syllabifier(BRACKET.sub(lambda m: m.group(1), line), mode="prose")
        if boundaries(BRACKET.findall(line)) != boundaries(pred):
            bad.append(f"{line}\n  {' | '.join(pred)}")
    assert not bad, "\n".join(bad)
