"""The MIT grant must not silently swallow data that is not ours to license.

`LICENSE` carves two things out of the MIT grant: the prose (CC BY) and the
government data (OGL-Alberta, Statistics Canada Open Licence). The data
carve-out is the one that rots. It names `data/` and `web/data/`; a new data
location arriving later is an ordinary thing to do and nothing about adding it
prompts anyone to reopen the licence. The failure is silent and runs the wrong
way: the repo would be asserting MIT over Government of Alberta data.

So the carve-out list is read out of `LICENSE` itself rather than restated
here. Add a data directory without declaring it and this fails; declare it and
it passes.

This does NOT check that the licence is the right one, or the attribution text
on the page: `tests/test_no_runtime_deps.py` pins that once `web/` exists.

The README restates the scope split in a table, a second copy of a fact. In
`edmonton-tax-viz` (where this test comes from) that table drifted from
`LICENSE-docs` within a day of both being written, so the last two tests tie
it back to `LICENSE-docs` in both directions: claiming CC BY over what is not
covered, or telling a forker less is granted than is, are both wrong in public.
"""

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

# Formats that are unambiguously a data payload. `.json` is deliberately absent:
# the repo uses it for config and expectations (`expected_columns.json`) as well
# as for data, so it cannot be classified by extension alone.
DATA_SUFFIXES = {".csv", ".geojson", ".gpkg", ".shp", ".parquet", ".topojson"}

# The carve-out blocks quote their paths as an indented bare-path block.
CARVE_OUT_PATH = re.compile(r"^ {4}([A-Za-z][\w./-]*/?)\s*$", re.M)

# The README's licence table writes README.md as prose, not as a path.
README_SELF = "this README"


def tracked_files() -> list[str]:
    out = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    )
    return out.stdout.splitlines()


@pytest.fixture(scope="module")
def licence_text() -> str:
    path = ROOT / "LICENSE"
    assert path.is_file(), "LICENSE is missing — the repo is public and needs one"
    return path.read_text()


@pytest.fixture(scope="module")
def prose_paths() -> set[str]:
    """The paths LICENSE-docs says CC BY covers, as declared there."""
    text = (ROOT / "LICENSE-docs").read_text()
    section = re.search(r"^## What this covers\n(.*?)^##", text, re.M | re.S)
    assert section, "LICENSE-docs has no '## What this covers' block to parse"
    paths = set(CARVE_OUT_PATH.findall(section.group(1)))
    assert paths, f"parsed no paths out of:\n{section.group(1)}"
    return paths


@pytest.fixture(scope="module")
def readme_prose_paths() -> set[str]:
    """The same list as the README's licence table states it to the public."""
    rows = [
        line
        for line in (ROOT / "README.md").read_text().splitlines()
        if line.startswith("|") and "](LICENSE-docs)" in line
    ]
    assert len(rows) == 1, (
        "expected exactly one README table row pointing at LICENSE-docs, found "
        f"{len(rows)} — the licence table was restructured:\n" + "\n".join(rows)
    )
    cell = rows[0].split("|")[1]
    paths = set(re.findall(r"`([^`]+)`", cell))
    if README_SELF in cell:
        paths.add("README.md")
    return paths


def test_prose_licence_covers_only_paths_that_exist(prose_paths):
    """A grant over a path that is not here is the error that actually shipped:
    `research/` lives outside this repo, so the CC BY scope named nothing."""
    tracked = tracked_files()
    missing = sorted(
        p
        for p in prose_paths
        if not any(f == p.rstrip("/") or f.startswith(p) for f in tracked)
    )
    assert not missing, (
        "LICENSE-docs grants CC BY over paths with no tracked files in this "
        f"repo: {missing}. Either the path moved, or it was never here."
    )


def test_readme_licence_table_matches_the_prose_licence(
    prose_paths, readme_prose_paths
):
    """Two copies of one scope split. The README is the copy the public reads,
    and nothing else would catch it drifting."""
    assert readme_prose_paths == prose_paths, (
        "The README's licence table and LICENSE-docs disagree about what CC BY "
        "covers.\n"
        f"  README claims, LICENSE-docs does not cover: {sorted(readme_prose_paths - prose_paths)}\n"
        f"  LICENSE-docs covers, README omits:          {sorted(prose_paths - readme_prose_paths)}\n"
        "LICENSE-docs is the grant; fix whichever is wrong, but they must agree."
    )


def test_docs_licence_exists():
    """Carve-out 1 points at LICENSE-docs; a dangling pointer grants nothing."""
    path = ROOT / "LICENSE-docs"
    assert path.is_file(), "LICENSE references LICENSE-docs, which does not exist"
    assert "CC BY 4.0" in path.read_text()


def test_licence_declares_the_data_directories(licence_text):
    """Guard the guard: if the path block stops parsing, the real check below
    silently passes on an empty carve-out list."""
    declared = set(CARVE_OUT_PATH.findall(licence_text))
    assert {"data/", "web/data/"} <= declared, (
        "LICENSE no longer declares the known data directories — the carve-out "
        f"block may have been reformatted. Parsed: {sorted(declared)}"
    )


def test_no_data_file_outside_the_carve_out(licence_text):
    declared = tuple(sorted(CARVE_OUT_PATH.findall(licence_text)))

    escaped = [
        f
        for f in tracked_files()
        if Path(f).suffix.lower() in DATA_SUFFIXES and not f.startswith(declared)
    ]

    assert not escaped, (
        "Data-shaped files are committed outside every path LICENSE carves out "
        "of the MIT grant, so the repo is claiming MIT over them:\n  "
        + "\n  ".join(escaped)
        + "\n\nIf these derive from open-government data, add their directory to "
        "carve-out 2 in LICENSE. If they are genuinely ours, add them to the "
        "MIT-covered list and say so here."
    )


def test_every_vendored_script_has_its_notice_and_carve_out(licence_text):
    """ISC and the like require the notice to travel with the copy."""
    assert "web/vendor/" in CARVE_OUT_PATH.findall(licence_text)
    scripts = [f for f in tracked_files() if f.startswith("web/vendor/") and f.endswith(".js")]
    assert scripts
    for f in scripts:
        notice = ROOT / (re.sub(r"(\.min)?\.js$", "", f) + ".LICENSE.txt")
        assert notice.is_file(), f"{f} has no {notice.name}"
        assert Path(f).name in licence_text, f"{f} is not named in LICENSE"
