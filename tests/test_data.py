"""The data files: each grade has the line that shows it."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site"))
sys.path.insert(0, str(ROOT / "tools"))
import build_pages as b  # noqa: E402
import refresh  # noqa: E402

ROWS = {f.stem: json.loads(f.read_text()) for f in (ROOT / "data/packages").glob("*.json")}


def test_shape():
    assert len(ROWS) >= 20
    for slug, r in ROWS.items():
        assert re.fullmatch(r"(cran|pypi)-[a-z0-9-]+", slug) and slug.startswith(r["ecosystem"].lower()), slug
        assert r["grade"] in ("breaks", "moved-dev", "moved", "examples", "not-affected", "unclear"), slug
        assert b.state(r) in b.STATES and r["summary"] and r["fix"] and r["where"] and r["version"], slug
        assert re.match(r"https://(cran\.r-project\.org/src/contrib|files\.pythonhosted\.org/packages)/", r["source_url"]), slug
        for s in r["sites"]:
            assert s["file"] and s["line"] > 0 and s["text"].strip() and s["note"], slug
        for x in r["links"]:
            assert x["url"].startswith("https://github.com/") and x["state"] in ("open", "closed"), slug


def test_breaks_has_a_site_and_a_date():
    for slug, r in ROWS.items():
        if r["grade"] == "breaks":
            assert r["sites"] and r["when"] in ("now", "shutdown", "nwisweb"), slug
            assert r["old_calls"] > 0, f"{slug}: the daily script cannot see the old call"


def test_quoted_line_shows_the_old_call():
    """A breaks row quotes at least one line that the scanner knows as an old call, or a line named in "watch"."""
    for slug, r in ROWS.items():
        if r["grade"] in ("breaks", "moved-dev"):
            pats = [refresh.OLD, *map(re.compile, r["watch"])]
            assert any(p.search(s["text"]) for s in r["sites"] for p in pats), slug


def test_fails_now_goes_through_a_usgs_library():
    for slug, r in ROWS.items():
        if r["when"] == "now":
            assert r["via"] in ("dataRetrieval", "dataretrieval", "bmi-nwis"), slug


def test_moved_uses_the_new_api():
    for slug, r in ROWS.items():
        if r["grade"] == "moved" and slug != "pypi-hydrotools":      # that one is a bundle without code
            assert r["new_calls"] > 0, slug


def test_functions():
    f = json.loads((ROOT / "data/functions.json").read_text())
    assert {"readNWISdv", "readNWISuv", "readNWISpeak", "readNWISrating"} <= {x["old"] for x in f["r"]["functions"]}
    for x in f["r"]["functions"]:
        assert x["new"] and (x["official_available_on"] in ("main (CRAN)", "develop") or x["old"] == "readNWISuse"), x["old"]
        assert x["stops_at"] or "no longer in the package" in x["note"], x["old"]


def test_timeline_is_in_order():
    steps = json.loads((ROOT / "data/timeline.json").read_text())["steps"]
    days = [s["date"] for s in steps]
    assert days == sorted(days) and days[-1] == "2027-02-22"
    for s in steps:
        assert str(int(s["date"][8:])) in s["quote"] and s["date"][:4] in s["quote"], s
        assert s["delay"] is None or f"{s['delay']} second" in s["quote"], s
