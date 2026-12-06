"""Execute every Python teaching example and enforce bilingual example parity."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2] / "learning"
PATTERN = re.compile(r"^\x60\x60\x60python\s*\n(.*?)^\x60\x60\x60\s*$", re.MULTILINE | re.DOTALL)


def chapters(language):
    return sorted((ROOT / language / "fundamentals").glob("[0-9][0-9].md"))


def blocks(path):
    return PATTERN.findall(path.read_text(encoding="utf-8"))


def test_chapter_parity():
    english = chapters("en")
    persian = chapters("fa")
    assert len(english) >= 2
    assert [p.name for p in english] == [p.name for p in persian]
    for en, fa in zip(english, persian, strict=True):
        assert len(blocks(en)) >= 2, en.name
        assert blocks(en) == blocks(fa), en.name


EXAMPLES = [
    pytest.param(path, index, block, id=f"{path.stem}-{index}")
    for path in chapters("en")
    for index, block in enumerate(blocks(path), start=1)
]


@pytest.mark.parametrize(("path", "index", "block"), EXAMPLES)
def test_teaching_example(path, index, block):
    # Each example must run on its own, in a fresh namespace.
    code = compile(block, f"{path}:{index}", "exec")
    exec(code, {"__name__": "__main__"})
