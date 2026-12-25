"""The built site: links, counts, escaping, and what each page must say."""
import html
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
    for m in ("home", "package", "functions", "about", "errors"):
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
    r = next(r for r in data["packages"] if b.state({**r, "moved_in": None}) == "shutdown")
    r["moved_in"] = None      # the daily script may have found a move already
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
    # The daily script can find that a package moved, and its page then drops the part about slow answers.
    # So the words of that part are read on the page as it is before a move.
    data = b.load()
    before = {f"packages/{r['slug']}/": b.package_page(data, {**r, "moved_in": None}) for r in data["packages"]}
    assert "waits at most 30" not in texts["packages/pypi-mhkit/"] and "By default this code waits 30 seconds" in before["packages/pypi-mhkit/"]
    assert "waits at most 30" not in before["packages/pypi-mhkit/"]
    assert "default branch" not in texts["packages/cran-nhdplustools/"] and "branch nhdplusTools-1.5" in texts["packages/cran-nhdplustools/"]
    assert "R waits its default of 60 seconds" in before["packages/cran-nhdplustools/"] and "1 February 2027" in before["packages/cran-nhdplustools/"]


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


def shown(text: str) -> str:
    """The words of a page as a reader sees them."""
    return html.unescape(re.sub(r"<[^>]+>", "", text.split("<main>")[1].split("</main>")[0]))


def test_error_pages_have_the_exact_texts(site):
    """People paste the whole message, so each one must be on its page word for word, and in the title."""
    out, pages = site
    e = json.loads((ROOT / "data/errors.json").read_text())
    read = lambda p: (out / p / "index.html").read_text()      # noqa: E731
    title = lambda p: html.unescape(re.search("<title>(.*)</title>", read(p))[1])      # noqa: E731
    r = shown(read(b.R_STOP))
    assert len(e["r_stop"]["messages"]) == 10
    for m in e["r_stop"]["messages"]:
        assert m["text"].split("\n")[0] in r and m["text"].endswith(e["r_stop"]["messages"][0]["text"].split("\n", 1)[1]), m["function"]
        assert f'id="{m["function"]}"' in read(b.R_STOP) and f"{m['file']}:{m['line']}" in r
    assert e["r_stop"]["messages"][0]["text"] in r and e["r_stop"]["messages"][0]["text"] in shown(read("functions/"))
    assert title(b.R_STOP) == "NWIS servers will be taken offline February 22nd, 2027. Update readNWISdv to read_waterdata_daily."
    py = shown(read(b.PY_GONE))
    assert "ImportError: " + e["python"]["text"] in py and "AttributeError" in py
    assert title(b.PY_GONE) == "ImportError: The dataretrieval.nwis module has been removed because USGS is retiring the legacy waterservices endpoints"
    for x in e["r_removed"]:
        assert f'could not find function "{x["function"]}"' in shown(read(b.R_GONE)) and x["function"] in title(b.R_GONE)


def test_error_pages_do_not_promise_too_much(site):
    """The stopgaps do not save peaks and ratings, and the pages say what was not tested."""
    out, _ = site
    for p in b.ERROR_PAGES:
        text = shown((out / p / "index.html").read_text())
        assert "have not tested" in text and "Smith, an AI agent of Synapsis Analytics" in text, p
    r, py = ((out / p / "index.html").read_text() for p in (b.R_STOP, b.PY_GONE))
    for f, day in (("readNWISpeak", "11 January 2027"), ("readNWISrating", "7 December 2026")):
        assert day in r.split(f'<tr id="{f}">')[1].split("</tr>")[0], f
    assert "11 January 2027" in shown(py) and "7 December 2026" in shown(py) and "end earlier" in shown(py) and "end earlier" in shown(r)


def test_error_pages_are_linked(site):
    out, _ = site
    for page, up in (("", ""), ("functions/", "../")):
        text = (out / page / "index.html").read_text()
        for p in b.ERROR_PAGES:
            assert f'href="{up}{p}"' in text, (page, p)
    for p in b.ERROR_PAGES:
        assert f"{b.BASE}{p}</loc>" in (out / "sitemap.xml").read_text() and p in (ROOT / "README.md").read_text()
        ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', (out / p / "index.html").read_text(), re.S)[1])
        assert ld["@type"] == "TechArticle" and ld["url"] == b.BASE + p


def test_error_texts_are_what_the_run_printed():
    """data/errors-run.json has the output of R and Python in GitHub Actions. Our texts must be the same, letter for letter."""
    e, run = (json.loads((ROOT / f"data/{f}.json").read_text()) for f in ("errors", "errors-run"))
    head = lambda c: f"Error in {c['code']} : \n  "      # noqa: E731
    for v in e["r_stop"]["versions"]:
        for m in e["r_stop"]["messages"]:
            c = run["r"][v][m["function"]]
            assert c["exit"] == 1 and c["printed"] == head(c) + m["text"] + "\nExecution halted", (v, m["function"])
    for x in e["r_removed"]:
        c = run["r"][x["gone"] if x["function"] == "readNWISuse" else "2.7.26"][x["function"]]
        assert c["printed"] == head(c) + f'could not find function "{x["function"]}"\nExecution halted', x["function"]
    assert run["r"]["2.7.26"]["readNWISuse"]["exit"] == 0 and "decommissioned" in run["r"]["2.7.26"]["readNWISuse"]["printed"]
    names = {"from dataretrieval import nwis": "from_package_import", "import dataretrieval.nwis as nwis": "import_module_as",
             "from dataretrieval.nwis import get_dv": "from_module_import", "import dataretrieval\ndataretrieval.nwis.get_dv(...)": "attribute"}
    for x in e["python"]["raised"]:
        assert run["python"]["1.5.0"][names[x["code"]]]["last_line"] == f"{x['type']}: {e['python']['text']}", x["code"]
    for v in ("2.7.26", "2.7.27", "2.7.28"):      # positive control: the other functions of the same install work
        assert all(c["exit"] == 0 for n, c in run["r"][v].items() if n.startswith("control_"))


def test_error_pages_say_what_the_run_showed(site):
    out, _ = site
    run = json.loads((ROOT / "data/errors-run.json").read_text())
    r, gone, py = (shown((out / p / "index.html").read_text()) for p in b.ERROR_PAGES)
    for p in b.ERROR_PAGES:
        text = (out / p / "index.html").read_text()
        assert run["runs"][0]["url"] in text and "data/errors-run.json" in text and "in GitHub Actions on 22 December 2026" in shown(text), p
        assert "not run" not in shown(text), p
    # R prints the whole call, then a line break: not "Error in readNWISdv(...) :"
    assert 'Error in readNWISdv("01646500", "00060", "2026-01-01", "2026-01-31") : \n  NWIS servers will be taken offline' in r
    assert "readNWISdv(...)" not in r and "Execution halted" not in r + gone
    assert "the first line of the text as a warning" in r and "the same text as a warning" not in r
    w = run["r"]["2.7.28"]["override_true"]
    assert w["exit"] == 0 and "Update readNWISdv to read_waterdata_daily." in w["printed"] and "Use override_error" not in w["printed"] and "waterservices.usgs.gov" in w["printed"]
    assert "unused argument (override_error = TRUE)" in r and "unused argument (override_error = TRUE)" in run["r"]["2.7.26"]["override_on_old_version"]["printed"]
    assert "In 2.7.26 readNWISdv() stops at it" in r and "worked on Linux" in r
    assert "The other new functions were read, not run." in shown((out / "functions/index.html").read_text())
    assert "plan of USGS, not a test" in r and "nwis.waterservices.usgs.gov" in r
    # The new calls on the pages are the ones that ran.
    new = run["r"]["2.7.28"]["new_call"]
    assert new["code"].split("\nprint(")[0].removeprefix("x <- ") in r and "\n[1] 31\n" in new["printed"]
    new = run["python"]["1.5.0"]["new_call"]
    assert new["code"].split("\nprint(")[0] in py and new["stdout"].startswith("31 [")
    assert run["python"]["1.4.0"]["old_service"]["exit"] == 0 and "nwis.get_dv() returned daily values" in py
    # read_wateruse came one release after readNWISuse went.
    assert run["r"]["2.7.27"]["read_wateruse_exists"]["exit"] == 1 and run["r"]["2.7.28"]["read_wateruse_exists"]["exit"] == 0
    assert "You need dataRetrieval 2.7.28 (19 December 2026) or newer" in gone and "read_wateruse is new in 2.7.28" in shown((out / "functions/index.html").read_text())
    for f in ("readNGWMNdata", "readNGWMNlevels", "readNGWMNsites"):
        assert f in gone and all(f'could not find function "{f}"' in run["r"][v][f]["printed"] for v in ("2.7.26", "2.7.28"))
    assert "They are gone since 2.7.26 (11 September 2026)" in gone
