"""The map app loads nothing from a third party at runtime (decided 2026-12-05).

Every file the browser fetches (scripts, styles, fonts, data, tiles) is served
from this repo's site: no CDN, no tile server, no third-party API. Libraries
are vendored into `web/vendor/`. A plain `<a href>` out is allowed: a link the
reader chooses to follow loads nothing.

The scan is deliberately blunt: ANY absolute or protocol-relative URL in a
page file fails, unless it is an `<a>` tag's `href` or an XML namespace URI.
A URL string in JS is almost always something the page fetches, and telling a
fetched one from an inert one by reading code is the judgement this test exists
to avoid. A new exemption is a decision, not a fix.

Not scanned: `web/vendor/`. A vendored library's own requests are driven by the
config the page passes it (scanned), but a library that phones home by default
would get through, so the choice of library is the guard there. Since
2026-12-06 that choice is d3 (its `d3.min.js` holds no fetch URL, only XML
namespaces and its header comment), and `test_vendored_scripts_are_the_chosen_library`
makes it a check: any other script in `web/vendor/` is a new library, which is
a decision (deck.gl, for one, loads loaders.gl workers from unpkg by default).

`web/` does not exist yet (Phase 4). Until it does, the fixture tests are the
proof the scanner fires; the real-tree tests skip and say why.

The attribution sentences are quoted from the licences themselves (fetched
2026-12-05): open.alberta.ca/licence prescribes the OGL-Alberta statement for
information from several providers; the Statistics Canada Open Licence,
"Acknowledgment of Source" (b), prescribes the value-added notice. The product
names and reference dates in the StatCan notice are the page's to fill; this
checks the fixed text only.
"""

import html
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
VENDOR = "vendor"

SCANNED_SUFFIXES = {".html", ".htm", ".js", ".mjs", ".css", ".json", ".svg"}

# The v1 renderer (decided 2026-12-06): d3, vendored with its version in the
# file name. Fonts and other non-script files in vendor/ are not libraries.
VENDOR_SCRIPT_SUFFIXES = {".js", ".mjs", ".cjs", ".wasm"}
ALLOWED_VENDOR_SCRIPT = re.compile(r"^d3-\d+\.\d+\.\d+(?:\.min)?\.js$")

# With a scheme, any host (`mapbox://styles/...` has no dot); without one, a
# dotted host (`//cdn.example.com/x.js`), so a JS `// comment` is not a URL.
# `{}` is allowed in a host so tile templates (`https://{s}.tile.x.org/{z}/...`)
# match.
URL = re.compile(
    r"(?i)(?:\b[a-z][a-z0-9+.-]*://[\w{}-]+(?:\.[\w{}-]+)*"
    r"|//[\w{}-]+(?:\.[\w{}-]+)+)"
    r"(?:/[^\s\"'`<>()]*)?"
)
# An <a> tag's href, wherever it is written (markup, or a JS template string).
ANCHOR_HREF = re.compile(r"""(?is)(<a\b[^>]*?\bhref\s*=\s*)(["'])[^"']*\2""")
XML_NAMESPACE = re.compile(r"(?i)^http://www\.w3\.org/\d{4}/")

OGL_ALBERTA = (
    "Contains information licensed under the Open Government Licence – Alberta."
)
# The city licences' own attribution statements (read 2026-12-06; copies in
# research/alberta-regional-viz/terms-2026-12-06/). The boundaries derive from both.
OGL_CITIES = (
    "Contains information licensed under the Open Government Licence – City of Edmonton.",
    "Contains information licensed under the Open Government Licence – City of Calgary.",
)
STATCAN = (
    "Adapted from Statistics Canada,",
    "This does not constitute an endorsement by Statistics Canada of this product.",
)


def external_urls(text: str) -> list[str]:
    """Absolute or protocol-relative URLs a page could load, in order."""
    text = ANCHOR_HREF.sub(r"\1\2\2", text)
    return [u for u in URL.findall(text) if not XML_NAMESPACE.match(u)]


def scan(web: Path) -> dict[str, list[str]]:
    """{relative path: [urls]} for every page file under `web` outside vendor/."""
    hits = {}
    for path in sorted(web.rglob("*")):
        rel = path.relative_to(web)
        if not path.is_file() or path.suffix.lower() not in SCANNED_SUFFIXES:
            continue
        if rel.parts[0] == VENDOR:
            continue
        urls = external_urls(path.read_text(encoding="utf-8", errors="replace"))
        hits[str(rel)] = urls
    return hits


def unapproved_vendor_scripts(web: Path) -> list[str]:
    """Scripts under `web/vendor/` that are not the chosen library."""
    vendor = web / VENDOR
    if not vendor.is_dir():
        return []
    return [
        str(path.relative_to(vendor))
        for path in sorted(vendor.rglob("*"))
        if path.is_file()
        and path.suffix.lower() in VENDOR_SCRIPT_SUFFIXES
        and not ALLOWED_VENDOR_SCRIPT.match(str(path.relative_to(vendor)))
    ]


def missing_attribution(page_html: str) -> list[str]:
    """The required sentences the page's visible text does not contain."""
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", page_html)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    text = re.sub(r"\s+", " ", text)
    return [s for s in (OGL_ALBERTA, *OGL_CITIES, *STATCAN) if s not in text]


# --- fixtures: the scanner fires on every way a page loads from outside -------

LOADS = {
    "script.html": '<script src="https://cdn.example.com/maplibre-gl.js"></script>',
    "protocol_relative.html": '<script src="//cdn.example.com/lib.js"></script>',
    "stylesheet.html": '<link rel="stylesheet" href="https://unpkg.com/x/x.css">',
    "preconnect.html": '<link rel="preconnect" href="https://fonts.gstatic.com">',
    "font.css": "@font-face { src: url(https://fonts.gstatic.com/s/x.woff2); }",
    "import.css": "@import url('https://fonts.googleapis.com/css2?family=X');",
    "fetch.js": 'fetch("https://api.example.org/v1/data.json").then(r => r.json());',
    "esm_import.mjs": 'import x from "https://esm.sh/some-lib";',
    "tiles.js": "const t = 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png';",
    "style.json": '{"sources": {"b": {"tiles": ["https://tiles.example.org/{z}/{x}/{y}.pbf"]}}}',
    "mapbox_scheme.js": 'map.setStyle("mapbox://styles/mapbox/streets-v12");',
    "img.html": '<img src="https://example.com/logo.png">',
    "img_in_js.js": "el.innerHTML = `<img src=\"https://example.com/a.png\">`;",
}

INERT = {
    "anchor.html": (
        '<a href="https://open.alberta.ca/licence">OGL</a> '
        '<a class="x" target="_blank" href=\'https://www.statcan.gc.ca/\'>StatCan</a>'
    ),
    "anchor_in_js.js": 'el.innerHTML = `<a href="https://github.com/x/y">source</a>`;',
    "namespace.svg": '<svg xmlns="http://www.w3.org/2000/svg" '
    'xmlns:xlink="http://www.w3.org/1999/xlink"></svg>',
    "relative.html": '<script src="vendor/maplibre-gl-4.7.1.js"></script>'
    '<link rel="stylesheet" href="./styles.css"><img src="data:image/png;base64,AA==">',
    "comment.js": "// see the decision row; a comment with a space is not a URL\n"
    "const half = a / b; // and division is not one either",
}


@pytest.mark.parametrize("name", sorted(LOADS))
def test_scanner_flags_each_kind_of_outside_load(tmp_path, name):
    (tmp_path / name).write_text(LOADS[name])
    assert scan(tmp_path)[name], f"{name} loads from outside but was not flagged"


@pytest.mark.parametrize("name", sorted(INERT))
def test_scanner_passes_links_namespaces_and_relative_paths(tmp_path, name):
    (tmp_path / name).write_text(INERT[name])
    assert scan(tmp_path)[name] == []


def test_scanner_finds_a_load_beside_an_allowed_link(tmp_path):
    """The anchor exemption must not swallow the rest of the line."""
    (tmp_path / "page.html").write_text(
        '<a href="https://open.alberta.ca/licence">OGL</a>'
        '<script src="https://cdn.example.com/x.js"></script>'
    )
    assert scan(tmp_path)["page.html"] == ["https://cdn.example.com/x.js"]


def test_scanner_skips_vendor_and_non_page_files(tmp_path):
    (tmp_path / VENDOR).mkdir()
    (tmp_path / VENDOR / "lib.js").write_text('"https://maplibre.org"')
    (tmp_path / "notes.txt").write_text("https://example.com")
    (tmp_path / "app.js").write_text("const x = 1;")
    assert scan(tmp_path) == {"app.js": []}


def test_vendor_check_flags_any_library_but_versioned_d3(tmp_path):
    vendor = tmp_path / VENDOR
    (vendor / "fonts").mkdir(parents=True)
    for name in ("d3-7.9.2.min.js", "d3-7.9.2.js", "d3-7.9.2.LICENSE.txt",
                 "fonts/source-sans-3.woff2"):
        (vendor / name).write_text("x")
    assert unapproved_vendor_scripts(tmp_path) == []
    for name in ("maplibre-gl-6.21.0.mjs", "deck.gl-9.4.2.min.js", "d3.min.js",
                 "d3-geo-3.1.2.min.js", "lib/d3-7.9.2.min.js", "draco_decoder.wasm"):
        (vendor / name).parent.mkdir(parents=True, exist_ok=True)
        (vendor / name).write_text("x")
        assert name in unapproved_vendor_scripts(tmp_path), f"{name} not flagged"
        (vendor / name).unlink()


def test_attribution_check_names_what_is_missing():
    full = (
        f"<footer><p>{OGL_ALBERTA}</p><p>{OGL_CITIES[0]}</p><p>{OGL_CITIES[1]}</p>"
        f"<p>{STATCAN[0]} Population estimates, "
        f"table 17-10-0155-01, 2025. {STATCAN[1]}</p></footer>"
    )
    assert missing_attribution(full) == []
    # Markup inside a sentence and an entity for the dash still read as the text.
    assert missing_attribution(
        full.replace("Licence – Alberta", "<a href='#'>Licence</a> &ndash;\n Alberta")
    ) == []
    assert missing_attribution(full.replace(OGL_ALBERTA, "")) == [OGL_ALBERTA]
    assert missing_attribution(full.replace(STATCAN[1], "")) == [STATCAN[1]]
    assert missing_attribution(full.replace(OGL_CITIES[1], "")) == [OGL_CITIES[1]]
    # Text that only exists inside a script is not shown to the reader.
    assert missing_attribution(f"<script>'{OGL_ALBERTA}'</script>")[0] == OGL_ALBERTA


# --- the real tree -------------------------------------------------------------

needs_web = pytest.mark.skipif(
    not WEB.is_dir(), reason="no web/ yet (Phase 4); the fixture tests carry the proof"
)


@needs_web
def test_web_loads_nothing_from_a_third_party():
    hits = scan(WEB)
    assert hits, "web/ exists but holds no page files to scan"
    bad = {path: urls for path, urls in hits.items() if urls}
    assert not bad, (
        "web/ loads from outside the site (vendor the file, or link it with "
        f"<a href>; docs/SPEC_phase1.md §'Phase 4 runtime'): {bad}"
    )


@needs_web
def test_web_index_carries_the_licence_attributions():
    index = WEB / "index.html"
    assert index.is_file(), "web/ exists but has no index.html"
    missing = missing_attribution(index.read_text(encoding="utf-8"))
    assert not missing, f"web/index.html is missing required attribution: {missing}"


@needs_web
def test_vendored_scripts_are_the_chosen_library():
    bad = unapproved_vendor_scripts(WEB)
    assert not bad, (
        "web/vendor/ holds a script that is not d3 (a new library is a decision; "
        f"docs/SPEC_phase1.md §'Phase 4 renderer'): {bad}"
    )
