"""The daily script: what counts as an old call, and when a package counts as moved."""
import io
import json
import sys
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import refresh as f  # noqa: E402


def n(line, path="pkg-1.0/pkg/a.py", watch=()):
    return f.count([(path, line)], watch)


def test_old_calls():
    for line in ('URL = "https://waterservices.usgs.gov/nwis/dv/"', "from dataretrieval import nwis", "from dataretrieval import NoSitesError, nwis",
                 "import dataretrieval.nwis as nwis", 'u = "https://nwis.waterdata.usgs.gov/nwis/peak"', 'u = "http://nwis.waterservices.usgs.gov/nwis/iv/"'):
        assert n(line)[0] == 1, line
    for line in ("dv <- dataRetrieval::readNWISdv(site, p)", "x <- whatNWISsites(countyCd = c)", "readNWISpeak (s)"):
        assert n(line, "MGBT/R/a.R")[0] == 1, line


def test_not_old_calls():
    for line in ("# https://waterservices.usgs.gov/nwis/dv/", "from dataretrieval import waterdata", "from dataretrieval import wqp",
                 'u = "https://api.waterdata.usgs.gov/ogcapi/v1/collections/daily/items"', 'u = "https://waterdata.usgs.gov/monitoring-location/USGS-1/"'):
        assert n(line)[0] == 0, line
    for line in ("readNWISDaily <- function(siteNumber)", "x <- readNWISInfo(s)", "x <- read_waterdata_daily(s)", "#' x <- readNWISdv(s)"):
        assert n(line, "EGRET/R/a.r")[0] == 0, line
    old = 'URL = "https://waterservices.usgs.gov/nwis/dv/"'
    for path in ("pkg-1.0/tests/a.py", "pkg-1.0/docs/conf.py", "pkg-1.0/setup.py", "pkg-1.0/pkg/test_a.py", "pkg-1.0/examples/a.py"):
        assert n(old, path)[0] == 0, path


def test_watch():
    assert n("url = ServiceURL().restful.nwis")[0] == 0
    assert n("url = ServiceURL().restful.nwis", watch=[r"restful\.nwis"])[0] == 1


def tgz(files):
    b = io.BytesIO()
    with tarfile.open(fileobj=b, mode="w:gz") as t:
        for name, text in files.items():
            i = tarfile.TarInfo(name)
            i.size = len(text)
            t.addfile(i, io.BytesIO(text.encode()))
    return b.getvalue()


def row(grade="breaks"):
    return {"name": "x", "grade": grade, "watch": [], "latest": None, "moved_in": None}


def test_update():
    new, old = "from dataretrieval import waterdata\n", "from dataretrieval import nwis\n"
    r = row()
    assert "still has the old calls" in f.update(r, "2.0", "2027-01-05", "x-2.0.tar.gz", tgz({"x-2.0/x/a.py": old + new}), "2027-01-06") and r["moved_in"] is None
    assert "old calls are gone" in f.update(r, "3.0", "2027-01-07", "x-3.0.tar.gz", tgz({"x-3.0/x/a.py": new}), "2027-01-08")
    assert r["moved_in"] == {"version": "3.0", "date": "2027-01-07"} and r["grade"] == "breaks"
    r = row()
    f.update(r, "2.0", "2027-01-05", "x-2.0.tar.gz", tgz({"x-2.0/x/a.py": "pass\n"}), "2027-01-06")
    assert r["moved_in"] is None and r["latest"]["state"] == "gone"
    r = row("moved")
    assert "not read yet" in f.update(r, "2.0", "2027-01-05", "x-2.0.tar.gz", tgz({"x-2.0/x/a.py": new}), "2027-01-06") and r["moved_in"] is None


def test_wheel_and_index():
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("x/a.py", "import dataretrieval.nwis\n")
    assert f.count(f.files("x-1.0-py3-none-any.whl", b.getvalue())) == (1, 0)
    assert f.cran_index("Package: MGBT\nVersion: 1.1.8\nDepends: R\n\nPackage: EGRET\nVersion: 3.0.12\n") == {"MGBT": "1.1.8", "EGRET": "3.0.12"}
    j = {"info": {"version": "2.0"}, "urls": [{"packagetype": "bdist_wheel", "upload_time": "2027-01-05T10:00:00", "url": "w"}, {"packagetype": "sdist", "upload_time": "2027-01-05T10:00:00", "url": "s"}]}
    assert f.pypi_release(j) == ("2.0", "2027-01-05", "s")


def test_known_version_of_each_row_is_in_its_address():
    for p in (ROOT / "data/packages").glob("*.json"):
        r = json.loads(p.read_text())
        assert r["version"] in r["source_url"], p.stem
