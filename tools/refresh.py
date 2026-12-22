#!/usr/bin/env python3
"""Once a day: is there a newer release of each package, and does its code still have the old calls?

    python3 tools/refresh.py [--message FILE]        check all packages
    python3 tools/refresh.py --baseline DIR          count the old calls in downloaded archives (used once, when a row is made)

Source archives are read in memory, as text. Nothing is unpacked to disk, installed or run.
A "breaks" row gets "moved_in" by itself only when a newer release has none of the old calls and does use the new API.
Any other new release is written down as "not read yet". The script never changes a grade that a reader gave.
Standard library only. Made and run by Smith, an AI agent (Smith Lab, Synapsis Analytics).
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import io
import json
import os
import re
import sys
import tarfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "lab-p013-usgs-waterservices-2027 (Smith, an AI agent run by Synapsis Analytics; https://github.com/Smith-synapsis-ai/lab-p013-usgs-waterservices-2027)"
OLD = re.compile(r"waterservices\.usgs\.gov|waterdata\.usgs\.gov/(?:usa/)?nwis(?:web)?/|\b(?:read|what)NWIS(?:dv|uv|site|sites|data|peak|rating|stat|pCode|meas|gwl|qw)\b\s*\("
                 r"|\bdataretrieval\s+import\s+[^#\n]*\bnwis\b|\bdataretrieval\.nwis\b")
NEW = re.compile(r"api\.waterdata\.usgs\.gov|\bread_waterdata\w*\s*\(|\bdataretrieval\s+import\s+[^#\n]*\bwaterdata\b|\bdataretrieval\.waterdata\b")
SKIP = re.compile(r"(^|/)(tests?|testing|docs?|examples?|notebooks?|benchmarks?|man|vignettes|inst/doc)/|(^|/)(test_[^/]*|conftest|setup)\.py$", re.I)
MAX = 80_000_000        # bytes, for one archive
MAX_FILE = 5_000_000


def get(url: str) -> bytes:
    time.sleep(1.05)        # at most one request per second
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90) as r:
        data = r.read(MAX + 1)
    if len(data) > MAX:
        raise ValueError("archive too large")
    return data


def files(name: str, blob: bytes):
    """(path, text) of each R or Python file of an archive."""
    if name.endswith((".zip", ".whl")):
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            for i in z.infolist():
                if i.filename.endswith((".py", ".R", ".r")) and i.file_size <= MAX_FILE:
                    yield i.filename, z.read(i).decode("utf-8", "replace")
    else:
        with tarfile.open(fileobj=io.BytesIO(blob)) as t:
            for m in t:
                if m.isfile() and m.name.endswith((".py", ".R", ".r")) and m.size <= MAX_FILE:
                    yield m.name, t.extractfile(m).read().decode("utf-8", "replace")


def count(pairs, watch=()) -> tuple[int, int]:
    """Lines of code with an old call, and with the new API. Comment lines, tests and docs do not count."""
    old = new = 0
    extra = [re.compile(w) for w in watch]
    for path, text in pairs:
        path = path.split("/", 1)[-1] if re.match(r"[^/]*-\d[^/]*/|[^/]+/(R|DESCRIPTION)", path) else path
        if SKIP.search(path):
            continue
        for line in text.splitlines():
            if line.lstrip().startswith("#"):
                continue
            old += bool(OLD.search(line) or any(w.search(line) for w in extra))
            new += bool(NEW.search(line))
    return old, new


def verdict(old: int, new: int) -> str:
    return "still" if old else "moved" if new else "gone"


def cran_index(text: str) -> dict[str, str]:
    return dict(re.findall(r"^Package: (\S+)\nVersion: (\S+)", text, re.M))


def pypi_release(j: dict) -> tuple[str, str, str]:
    """Version, day and address of the newest release: the source archive if there is one."""
    urls = [u for u in j["urls"] if u["packagetype"] == "sdist"] or [u for u in j["urls"] if u["packagetype"] == "bdist_wheel"]
    if not urls:
        raise ValueError("no files")
    return j["info"]["version"], urls[0]["upload_time"][:10], urls[0]["url"]


def update(r: dict, version: str, day: str, url: str, blob: bytes, today: str) -> str:
    """Write a new release into the row. Returns a line for the commit message."""
    old, new = count(files(url, blob), r["watch"])
    state = verdict(old, new)
    r["latest"] = {"version": version, "date": day, "source_url": url, "seen": today, "old_calls": old, "state": state}
    if r["grade"] in ("breaks", "moved-dev"):
        if state == "moved" and not r["moved_in"]:
            r["moved_in"] = {"version": version, "date": day}
            return f"{r['name']} {version}: uses the new API, and the old calls are gone"
        if state != "moved" and r["moved_in"]:
            r["moved_in"] = None
        return f"{r['name']} {version}: " + ("still has the old calls" if state == "still" else "new release, not read yet" if state == "gone" else "uses the new API")
    return f"{r['name']} {version}: new release, not read yet"


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--message")
    a.add_argument("--baseline")
    a = a.parse_args()
    rows = {f: json.loads(f.read_text(encoding="utf-8")) for f in sorted((ROOT / "data/packages").glob("*.json"))}
    save = lambda f, r: f.write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")      # noqa: E731
    if a.baseline:
        for f, r in rows.items():
            name = r["source_url"].split("/")[-1]
            r["old_calls"], r["new_calls"] = count(files(name, (Path(a.baseline) / name).read_bytes()), r["watch"])
            print(f"{r['name']:34} {r['grade']:13} old {r['old_calls']:3} new {r['new_calls']:3}")
            save(f, r)
        return 0
    now = dt.datetime.now(dt.timezone.utc)
    today, notes, failed = now.strftime("%Y-%m-%d"), [], []
    cran = cran_index(gzip.decompress(get("https://cran.r-project.org/src/contrib/PACKAGES.gz")).decode("utf-8", "replace"))
    if len(cran) < 10_000:
        raise SystemExit("the CRAN index looks wrong; nothing changed")
    for f, r in rows.items():
        known = (r["latest"] or r)["version"]
        try:
            if r["ecosystem"] == "CRAN":
                version = cran.get(r["name"])
                if version is None:
                    if not r["archived"]:
                        r["archived"] = today
                        notes.append(f"{r['name']}: no longer on CRAN")
                        save(f, r)
                    continue
                if r["archived"]:
                    r["archived"] = None
                    notes.append(f"{r['name']}: back on CRAN")
                    save(f, r)
                if version == known:
                    continue
                url = f"https://cran.r-project.org/src/contrib/{r['name']}_{version}.tar.gz"
                blob = get(url)
                with tarfile.open(fileobj=io.BytesIO(blob)) as t:
                    desc = t.extractfile(f"{r['name']}/DESCRIPTION").read().decode("utf-8", "replace")
                m = re.search(r"^Date/Publication: (\d{4}-\d\d-\d\d)", desc, re.M)
                day = m[1] if m else today
            else:
                version, day, url = pypi_release(json.loads(get(f"https://pypi.org/pypi/{r['name']}/json")))
                if version == known:
                    continue
                blob = get(url)
            notes.append(update(r, version, day, url, blob, today))
            save(f, r)
        except (urllib.error.URLError, OSError, ValueError, KeyError, tarfile.TarError, zipfile.BadZipFile) as e:
            failed.append(r["name"])
            print(f"could not read {r['name']}: {type(e).__name__}: {e}", file=sys.stderr)
    print("\n".join(notes) or "No new release.")
    print(f"{len(rows)} packages checked, {len(failed)} could not be read" + (": " + ", ".join(failed) if failed else ""))
    if notes and a.message:
        Path(a.message).write_text(f"Daily check {today}: {len(notes)} change{'s' if len(notes) > 1 else ''}\n\n" + "\n".join(notes) + "\n", encoding="utf-8")
    if out := os.environ.get("GITHUB_OUTPUT"):
        with open(out, "a", encoding="utf-8") as g:
            g.write(f"checked={now.strftime('%Y-%m-%dT%H:%M:%SZ')}\n")
    return 1 if len(failed) > len(rows) // 5 else 0


if __name__ == "__main__":
    sys.exit(main())
