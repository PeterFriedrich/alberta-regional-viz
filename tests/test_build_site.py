"""The deployed copy of the page (scripts/build_site.py, docs/WEB_CACHE_BUSTING.md)."""
import hashlib
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import build_site  # noqa: E402

WEB = REPO / "web"


def test_every_script_and_stylesheet_carries_its_content_hash(tmp_path):
    out = tmp_path / "site"
    build_site.build(WEB, out)
    page = (out / "index.html").read_text(encoding="utf-8")
    got = dict(re.findall(r'(?:src|href)="([^"?:]+\.(?:js|css))(?:\?v=([0-9a-f]+))?"', page))
    want = {str(p.relative_to(out)): hashlib.sha256(p.read_bytes()).hexdigest()[:10]
            for p in out.rglob("*") if p.suffix in (".js", ".css")}
    assert got == want


def test_only_the_page_differs_from_web(tmp_path):
    out = tmp_path / "site"
    build_site.build(WEB, out)
    files = lambda root: {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file()}
    source, built = files(WEB), files(out)
    assert source.keys() == built.keys()
    assert [f for f in source if source[f] != built[f]] == ["index.html"]


@pytest.mark.parametrize("page, says", [
    ('<script src="gone.js"></script>', "gone.js"),
    ("<p>no assets</p>", "stamped 0 of 0"),
    ('<script src="a.js"></script><script type="module" src="a.js"></script>', "stamped 1 of 2"),
])
def test_the_build_stops_when_the_page_drifts(tmp_path, page, says):
    (tmp_path / "a.js").write_text("")
    with pytest.raises(SystemExit, match=says):
        build_site.stamp(page, tmp_path)


def test_the_data_files_are_revalidated_on_every_load():
    """They aren't stamped, so a plain fetch could pair new code with cached old data."""
    fetches = re.findall(r"fetch\(.*", (WEB / "app.js").read_text(encoding="utf-8"))
    assert len(fetches) == 1 and 'cache: "no-cache"' in fetches[0]


def test_nothing_publishes_the_site_by_itself():
    """Publishing waits for the owner (docs/SPEC_phase1.md, "Order of work")."""
    flow = (REPO / ".github/workflows/deploy.yml").read_text(encoding="utf-8")
    triggers = re.search(r"^on:\n((?:[ #].*\n|\n)+)", flow, re.M).group(1)
    assert re.findall(r"^  (\w+):", triggers, re.M) == ["workflow_dispatch", "pull_request"]
    jobs = dict(re.findall(r"^  (\w+):\n((?:    .*\n|\n)+)", flow.split("\njobs:\n")[1], re.M))
    publishers = [name for name, body in jobs.items() if "deploy-pages" in body or "pages: write" in body]
    assert publishers == ["deploy"]
    assert "    if: github.event_name == 'workflow_dispatch'\n" in jobs["deploy"]
