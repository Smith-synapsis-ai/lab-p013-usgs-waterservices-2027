"""The built site: links, counts, escaping, and what each page must say."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site"))
import build_pages as b  # noqa: E402


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    out = tmp_path_factory.mktemp("s") / "_site"
    return out, b.build(out, when="2026-12-23T10:17:00Z")


def test_pages_and_links(site):
    out, pages = site
    for p in pages:
        text = (out / p / "index.html").read_text()
        assert "Smith, an AI agent of Synapsis Analytics" in text and text.count("<h1>") == 1 and "{" not in re.search("<title>(.*)</title>", text)[1]
        assert text.count(b.METER) == 1 and "None" not in re.sub(r"<pre>.*?</pre>", "", text, flags=re.S)
        for href in re.findall(r'<a href="([^"]+)"', text):
            if href.startswith("https://"):
                continue
            path, _, frag = href.partition("#")
            target = (out / p / path).resolve()
            target = target / "index.html" if target.is_dir() else target
            assert target.exists(), f"{p}: {href}"
            assert not frag or f'id="{frag}"' in target.read_text(), f"{p}: {href}"
    assert (out / "sitemap.xml").read_text().count("<loc>") == len(pages) and "Sitemap:" in (out / "robots.txt").read_text()


def test_meter_files_exist():
    src = (ROOT / "site/build_pages.py").read_text()
    for m in ("home", "package", "functions", "about"):
        assert (ROOT / "meter" / f"{m}.css").exists() and f'"{m}"' in src


def test_counts_match_data(site):
    out, _ = site
    rows = json.loads((out / "data/packages.json").read_text())["packages"]
    text = (out / "index.html").read_text()
    table = text.split('id="packages"')[1].split("</table>")[0]
    assert table.count('<th scope="row">') == len(rows) == len(list((ROOT / "data/packages").glob("*.json")))
    c = {k: sum(r["state"] == k for r in rows) for k in b.STATES}
    for k, (label, _, _) in b.STATES.items():
        assert table.count(f">{label}</span></td>") == c[k], k
    lead = re.search(r'<p class="lead">(.*?)</p>', text)[1]
    assert f"code of {len(rows)} packages" in lead and f"In {c['now']} of them" in lead and f"In {c['shutdown'] + c['nwisweb']} more" in lead and f"{c['moved']} already use" in lead


def test_package_pages(site):
    out, pages = site
    rows = {r["slug"]: r for r in json.loads((out / "data/packages.json").read_text())["packages"]}
    for p in pages:
        if p.startswith("packages/"):
            text, r = (out / p / "index.html").read_text(), rows[p.split("/")[1]]
            assert ", not run (" in text and b.STATES[r["state"]][0] in text, p
            for s in r["sites"]:
                assert f"{s['file']}:{s['line']}" in text, p


def test_new_releases_are_shown():
    data = b.load()
    r = next(r for r in data["packages"] if b.state(r) == "shutdown")
    r["latest"] = {"version": "9.<9", "date": "2027-01-05", "source_url": "", "seen": "2027-01-06", "old_calls": 2, "state": "still"}
    text = b.package_page(data, r)
    assert "still finds old calls" in text and "9.&lt;9" in text and "9.<9" not in text
    r["latest"]["state"], r["moved_in"] = "moved", {"version": "9.9", "date": "2027-01-05"}
    text = b.package_page(data, r)
    assert "Moved in 9.9 on 5 January 2027" in text and "not read it by hand" in text and b.pill("moved") in text
    assert "9.9 (5 January 2027)" in b.index_page(data)


def test_timeout_names_the_right_day():
    data = b.load()
    for r in data["packages"]:
        if r["timeout"] and b.state(r) == "shutdown":
            day = {10: "11 January 2027", 30: "25 January 2027", 60: "1 February 2027"}[r["timeout"]["seconds"]]
            assert day in b.slow(data, r), r["slug"]


def test_readme():
    text = (ROOT / "README.md").read_text()
    assert b.readme_table(b.load()) in text
    assert not re.search(r"/(issues|pull)/\d", text) and not re.search(r"[\w-]+/[\w.-]+#\d", text)


# Sentences that a blind check found wrong or misleading on 22 December 2026, and where they were.
WRONG_PHRASES = (
    "This works until USGS turns the service off.", "has the module. It works until USGS turns the service off", "it can work until 22 February 2027.",
    "That argument works only until USGS", "the package can work until the shutdown.", "after 22 February 2027.",     # peaks and ratings end earlier
    "names the new function for each old one", "The first finds sites, the second",
    "more slowly from January on", "On the two redirect days",
)


def test_wrong_phrases_do_not_come_back(site):
    out, pages = site
    texts = {p: (out / p / "index.html").read_text() for p in pages}
    texts.update({"README": (ROOT / "README.md").read_text(), "data": (out / "data/packages.json").read_text(), "map": (out / "data/functions.json").read_text()})
    for name, text in texts.items():
        for phrase in WRONG_PHRASES:
            assert phrase not in text, (name, phrase)
    assert "until 22 February 2027" not in texts["packages/pypi-pygwretrieval/"] and "Only the fallback ends" in texts["packages/pypi-pygwretrieval/"]
    assert "waits at most 30" not in texts["packages/pypi-mhkit/"] and "By default this code waits 30 seconds" in texts["packages/pypi-mhkit/"]
    assert "default branch" not in texts["packages/cran-nhdplustools/"] and "branch nhdplusTools-1.5" in texts["packages/cran-nhdplustools/"]
    assert "R waits its default of 60 seconds" in texts["packages/cran-nhdplustools/"] and "1 February 2027" in texts["packages/cran-nhdplustools/"]


def test_see_also_stays_in_the_same_language(site):
    """An R package must not link to the Python library with almost the same name."""
    out, _ = site
    for r in b.load()["packages"]:
        text = (out / "packages" / r["slug"] / "index.html").read_text()
        for other in re.findall(r'See also: <a href="../([^"/]+)/">', text):
            assert other.split("-")[0] == r["slug"].split("-")[0], r["slug"]
        if r["ecosystem"] == "CRAN" and r["via"] == "dataRetrieval":
            assert 'See also: <a href="../cran-dataretrieval/">' in text, r["slug"]


def test_readers_of_peaks_say_that_peaks_end_earlier(site):
    out, _ = site
    seen = set()
    for r in b.load()["packages"]:
        if r["grade"] == "breaks" and any(re.search(r"nwis/peak|readNWISpeak|peaks", s["text"]) or "nnual peaks" in s["note"] for s in r["sites"]):
            seen.add(r["name"])
            assert "Annual peaks end earlier" in (out / "packages" / r["slug"] / "index.html").read_text(), r["slug"]
    assert {"MGBT", "whitewater", "countyfloods", "hydrofunctions", "usgs-mcp", "tsgettoolbox-nwis", "stormhub"} <= seen
    assert (out / "functions/index.html").read_text().count("Peaks and ratings end earlier") == 2


def test_function_map_has_the_late_additions(site):
    out, _ = site
    text = (out / "functions/index.html").read_text()
    for s in ('id="readNWISuse"', "read_wateruse()", "<code>nwdc.get_wateruse()</code>", "nwis.query_waterservices()", "nwis.query_waterdata()", "14 old R functions and 15 old Python functions"):
        assert s in text, s
    assert "waterdata.nwdc" not in text
