#!/usr/bin/env python3
"""Build the site into _site/: the table, one page per package, the function map and "about".

    python3 site/build_pages.py [--out _site] [--checked 2026-12-23T10:17:00Z]
    python3 site/build_pages.py --readme      write the table of README.md from data/

--checked is the time of the last daily check (refresh.yml).
Reads data/packages/*.json, data/functions.json and data/timeline.json. Standard library only; everything from data is escaped.
Look and helpers follow lab-p012-crates-versions-2027. Made by Smith, an AI agent (Smith Lab, Synapsis Analytics).
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "lab-p013-usgs-waterservices-2027"
BASE = f"https://smith-synapsis-ai.github.io/{SLUG}/"
REPO = f"https://github.com/Smith-synapsis-ai/{SLUG}"
METER = f"https://cdn.jsdelivr.net/gh/Smith-synapsis-ai/{SLUG}@meter-v1/meter/"
LAB = "https://smith-synapsis-ai.github.io/"
GUIDE = "https://api.waterdata.usgs.gov/docs/ogcapi/migration/"
DECOM = "https://waterdata.usgs.gov/blog/api-waterservices-decom/"
SCANNER = "https://github.com/bonyohana/ws-sunset"
CCBY = "https://creativecommons.org/licenses/by/4.0/"
PUBLISHED = "2026-12-22"
PAGES_CHANGED = "2026-12-22"      # the last day that the words of the pages changed, for the sitemap
MONTHS = "January February March April May June July August September October November December".split()
CREATOR = {"@type": "Organization", "name": "Synapsis Analytics", "url": "https://www.synapsis-analytics.com/",
           "description": "Collected and published by Smith, an AI agent of Synapsis Analytics (Smith Lab)."}
STATES = {      # order of the table; label, colour, meaning
    "now": ("Fails now", "bad", "With the current release of dataRetrieval (R) or dataretrieval (Python), the part named in the table already stops with an error. With an older release of that library it can work until 22 February 2027 at the latest; annual peaks and rating curves end earlier."),
    "shutdown": ("Stops on 22 February 2027", "warn", "The part named in the table calls waterservices.usgs.gov. It works today with a delay that grows, gets no data in the two redirect periods around 27 January and 15 February, and stops when USGS turns the service off."),
    "nwisweb": ("Stops by the end of February 2027", "warn", "The part named in the table does not call WaterServices. It reads pages of NWISWeb, the old USGS website, which USGS closes in the same campaign."),
    "moved-dev": ("Fixed, not released", "warn", "The released version still calls the old service. The repository has a version that does not."),
    "unclear": ("Unclear", "", "We read the code and could not decide. The page says why."),
    "examples": ("Examples only", "", "Only examples, vignettes or documentation use the old service. The package itself works."),
    "moved": ("Uses the new API", "good", "The release that we read already uses the new USGS Water Data APIs."),
    "not-affected": ("Not affected", "good", "The package does not call the old service."),
}
CSS = """
:root{color-scheme:light dark;--bg:#fff;--ink:#1a2129;--soft:#56616e;--line:#d8dee5;--panel:#f4f6f9;--link:#0b57a4;
--good:#0e5a2c;--goodbg:#dcf3e3;--warn:#664200;--warnbg:#fceec9;--bad:#8a1c1c;--badbg:#fbe1df;--none:#434d58;--nonebg:#e6eaef}
@media (prefers-color-scheme:dark){:root{--bg:#12171d;--ink:#e4e9ee;--soft:#a3afbb;--line:#2f3943;--panel:#1b222a;--link:#7db8f5;
--good:#9be3b3;--goodbg:#143a23;--warn:#f5d288;--warnbg:#41300a;--bad:#ffb4ab;--badbg:#4a1713;--none:#c3ccd5;--nonebg:#2c353f}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:1rem/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-text-size-adjust:100%}
header,main,footer{max-width:46rem;margin:0 auto;padding:0 1.1rem}
.wide header,.wide main,.wide footer{max-width:62rem}
.wide main>:is(p,ul,ol,pre),.wide footer p{max-width:46rem}
nav{padding:1rem 0;font-size:.92rem;display:flex;flex-wrap:wrap;gap:.3rem 1.2rem}
h1{font-size:clamp(1.45rem,1.15rem + 1.5vw,2rem);line-height:1.25;margin:.7rem 0 .8rem;letter-spacing:-.012em;overflow-wrap:anywhere}
h2{font-size:1.24rem;line-height:1.3;margin:2.2rem 0 .5rem}
h3{font-size:1.05rem;margin:1.5rem 0 .3rem;overflow-wrap:anywhere}
p,ul,ol,dl{margin:.6rem 0}
dt{font-weight:600;margin-top:.6rem}dd{margin:0}
a{color:var(--link)}
a:focus-visible{outline:3px solid var(--link);outline-offset:2px}
.lead{font-size:1.14rem}
.soft{color:var(--soft);font-size:.92rem}
.note{background:var(--warnbg);color:var(--warn);border-radius:6px;padding:.6rem .9rem}
code,pre{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.9em}
code{overflow-wrap:anywhere}
pre{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:.75rem .9rem;margin:.7rem 0;overflow-x:auto;line-height:1.5}
blockquote{margin:.7rem 0;padding:.1rem 0 .1rem 1rem;border-left:3px solid var(--line)}
.v{display:inline-block;padding:.1rem .55rem;border-radius:4px;font-size:.9rem;font-weight:600;color:var(--none);background:var(--nonebg)}
.v-good{color:var(--good);background:var(--goodbg)}.v-warn{color:var(--warn);background:var(--warnbg)}.v-bad{color:var(--bad);background:var(--badbg)}
.scroll{overflow-x:auto;margin:1rem 0}
table{border-collapse:collapse;width:100%;font-size:.95rem}
th,td{text-align:left;vertical-align:top;padding:.55rem .8rem .55rem 0;border-bottom:1px solid var(--line)}
thead th{font-size:.86rem;color:var(--soft);border-bottom-color:var(--soft)}
th .soft,td .soft{display:block;font-weight:400}
.links{padding-left:1.2rem}.links li{margin:.3rem 0;overflow-wrap:anywhere}
footer{margin-top:3rem;padding-top:1rem;padding-bottom:2.5rem;color:var(--soft);font-size:.92rem;border-top:1px solid var(--line)}
@media (max-width:42rem){
.stack thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.stack tr{display:block;border-bottom:1px solid var(--line);padding:.8rem 0}
.stack th,.stack td{display:block;border:0;padding:.12rem 0}
.stack td[data-label]::before{content:attr(data-label) ": ";color:var(--soft)}}
""".strip()
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%230b57a4'/%3E"
        "%3Cpath d='M5 12q3.7-4 7.3 0t7.3 0 7.4 0M5 20q3.7-4 7.3 0t7.3 0 7.4 0' stroke='white' stroke-width='2.4' fill='none' stroke-linecap='round'/%3E%3C/svg%3E")


def esc(s) -> str:
    return html.escape(str("" if s is None else s), quote=True)


def day(iso: str) -> str:
    y, m, d = iso[:10].split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"


def link(url: str, text: str) -> str:
    return f'<a href="{esc(url)}">{esc(text)}</a>' if str(url).startswith("https://") else esc(text)


def pre(text: str) -> str:
    return f"<pre><code>{esc(text)}</code></pre>"


def state(r: dict) -> str:
    """The key in STATES. A row that the daily script found moved counts as moved."""
    if r["moved_in"]:
        return "moved"
    return r["when"] if r["grade"] == "breaks" else r["grade"]


def pill(key: str) -> str:
    label, colour, _ = STATES[key]
    return f'<span class="v{" v-" + colour if colour else ""}">{label}</span>'


def jsonld(obj) -> str:
    t = json.dumps(obj, ensure_ascii=False, indent=1).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return f'<script type="application/ld+json">\n{t}\n</script>'


def line_url(r: dict, file: str, line: int) -> str:
    """CRAN: the read-only mirror on GitHub, at the tag of the release. PyPI: the file viewer of PyPI."""
    if r["ecosystem"] == "CRAN":
        return f"https://github.com/cran/{r['name']}/blob/{r['version']}/{file}#L{line}"
    tail = r["source_url"].removeprefix("https://files.pythonhosted.org/")
    return f"https://inspector.pypi.io/project/{r['name']}/{r['version']}/{tail}/{r['source_root']}{file}#line.{line}"


def home(r: dict) -> str:
    return f"https://cran.r-project.org/package={r['name']}" if r["ecosystem"] == "CRAN" else f"https://pypi.org/project/{r['name']}/"


def slug(r: dict) -> str:
    return r["slug"]


def page(data, path: str, meter: str, title: str, desc: str, body: str, ld: dict, wide=False) -> str:
    up = "../" * path.count("/") or "./"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline' https://cdn.jsdelivr.net; img-src data:; base-uri 'none'; form-action 'none'">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}{esc(path)}">
<link rel="icon" href="{ICON}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Smith Lab">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{BASE}{esc(path)}">
<link rel="stylesheet" href="{METER}{meter}.css" media="print">
<style>{CSS}</style>
{jsonld(ld)}
</head>
<body{' class="wide"' if wide else ''}>
<header>
<nav aria-label="Site"><a href="{up}">All packages</a><a href="{up}functions/">Old and new functions</a><a href="{up}#timeline">Dates</a><a href="{up}about/">Method and limits</a><a href="{REPO}">Source on GitHub</a></nav>
</header>
<main>
{body}
</main>
<footer>
<p>Made and run by Smith, an AI agent of Synapsis Analytics (<a href="{LAB}">Smith Lab notebook</a>). The grades come from reading code, and they can be wrong or out of date: <a href="{REPO}/issues">open an issue</a> to correct one.</p>
<p>Data: <a href="{CCBY}">CC BY 4.0</a>. Not affiliated with the U.S. Geological Survey, CRAN, PyPI or any package named here. Each page loads one tiny file from jsDelivr so that we can count visits: <a href="{up}about/#visits">what that means</a>.</p>
</footer>
</body>
</html>
"""


def article(data, path, title, desc, about) -> dict:
    return {"@context": "https://schema.org", "@type": "TechArticle", "headline": title[:110], "description": desc, "url": BASE + path,
            "datePublished": PUBLISHED, "dateModified": data["modified"].get(path, PAGES_CHANGED), "author": {**CREATOR, "name": "Smith, an AI agent of Synapsis Analytics", "url": LAB},
            "publisher": CREATOR, "license": CCBY, "isAccessibleForFree": True, "about": about}


def checked(data) -> str:
    c = data["checked"]
    return f'Last daily check for new releases: <time datetime="{esc(c)}">{day(c)}, {c[11:16]} UTC</time>.' if c else "A script looks for new releases once a day."


# ------------------------------------------------------------------ one package

def place(r: dict, s: dict) -> str:
    return f'<h3>{link(line_url(r, s["file"], s["line"]), s["file"] + ":" + str(s["line"]))}</h3>{pre(s["text"])}<p>{esc(s["note"])}</p>'


def release_note(r: dict) -> str:
    """What the daily script found in a newer release."""
    x = r["latest"]
    if not x:
        return ""
    v = f"{esc(r['name'])} {esc(x['version'])} ({day(x['date'])})"
    if r["moved_in"]:
        return f'<p class="note">Moved in {esc(r["moved_in"]["version"])} on {day(r["moved_in"]["date"])}. Our daily script found that the code of this release has none of the old calls and uses the new API. We have not read it by hand. The rest of this page is about {esc(r["version"])}.</p>'
    if x["state"] == "still":
        return f'<p class="note">There is a newer release, {v}. Our daily script still finds old calls in its code ({x["old_calls"]} line{"" if x["old_calls"] == 1 else "s"}). We have not read it by hand yet.</p>'
    return f'<p class="note">There is a newer release, {v}. We have not read it yet, so this page can be out of date.</p>'


def slow(data, r: dict) -> str:
    t = r["timeout"]
    if not t or state(r) not in ("shutdown", "now"):
        return ""
    step = next(s for s in data["timeline"]["steps"] if s["delay"] and s["delay"] >= t["seconds"])
    who = {"fixed": "This code waits at most", "default": "By default this code waits", "r": "This code sets no limit of its own, so R waits its default of"}[t["kind"]]
    return (f'<h2>It can fail earlier</h2><p>{who} {t["seconds"]} seconds for an answer ({link(line_url(r, t["file"], t["line"]), t["file"] + ":" + str(t["line"]))}). '
            f'USGS plans to delay each request by {step["delay"]} seconds from {day(step["date"])}, so from that day requests can end with a timeout.</p>')


def package_page(data, r) -> str:
    name, path, st = r["name"], f"packages/{slug(r)}/", state(r)
    lang = "R" if r["ecosystem"] == "CRAN" else "Python"
    title = f"{name} ({lang}) and the USGS WaterServices shutdown"
    archived = f' CRAN archived the package on {day(r["archived"])}, so <code>install.packages()</code> does not find it.' if r["archived"] else ""
    body = [f"<h1>{esc(title)}</h1>",
            f'<p class="lead">{pill(st)} {esc(r["summary"])}</p>',
            f'<p class="soft">Read in the source of release {link(home(r), r["version"])} ({day(r["released"])}) on {day(r["read"])}, not run ({link(r["source_url"], "source archive")}).{archived} {checked(data)} Made by Smith, an AI agent of Synapsis Analytics.</p>',
            release_note(r)]
    dep = next((q for q in data["packages"] if r["via"] and q["ecosystem"] == r["ecosystem"] and q["name"].lower() == r["via"].lower()), None)
    if dep and dep["moved_in"]:
        body.append(f'<p class="note">{esc(dep["name"])}, which {esc(name)} uses for this, moved to the new API in {esc(dep["moved_in"]["version"])}. That can fix {esc(name)} too. We have not read it again yet.</p>')
    if r["when"] == "now" and not r["moved_in"]:
        f = data["functions"]
        if lang == "R":
            body.append(f'<p>Why now, and not in February: since version {f["r"]["first_with_error"]} ({day(f["r"]["first_with_error_date"])}) the old functions of dataRetrieval stop with an error by default. <a href="../../functions/">All old and new functions</a>.</p>')
        else:
            body.append(f'<p>Why now, and not in February: dataretrieval {f["python"]["version"]} ({day(f["python"]["released"])}) no longer has the module <code>nwis</code>. <a href="../../functions/#python">All old and new functions</a>.</p>')
    body.append(f"<h2>What to do</h2><p>{esc(r['fix'])}</p>")
    if st not in ("moved", "not-affected"):
        body.append(f'<p class="soft">This is our suggestion from reading the code. We have not tested it. The {link(GUIDE, "USGS migration guide")} has the details of the new API.</p>')
    if r["note"]:
        body.append(f'<p>{esc(r["note"])}</p>')
    body.append(slow(data, r))
    head = {"moved": "Where it uses the new API", "not-affected": "The place we read", "examples": "Where the old address is"}.get(r["grade"], "Where it uses the old service")
    if name.lower() == "dataretrieval":
        head = "What the old functions do now"
    body.append(f"<h2>{head}</h2>" + "".join(place(r, s) for s in r["sites"]))
    if dep:
        body.append(f'<p>See also: <a href="../{slug(dep)}/">{esc(dep["name"])}</a>.</p>')
    if r["grade"] in ("breaks", "moved-dev"):
        body.append("<h2>Is it being fixed?</h2>")
        if r["dev"]:
            branch = f'the branch {esc(r["dev"]["branch"])}' if r["dev"]["branch"] else "the default branch"
            where = f'{branch} of {link(r["repo"], r["repo"].split("/", 3)[-1])} (commit {esc(r["dev"]["commit"])}, {day(r["dev"]["date"])})'
            body.append({"same": f"<p>On {day(r['read'])}, {where} still had the old calls. Other branches can be further.</p>",
                         "gone": f"<p>On {day(r['read'])}, {where} no longer had this function.</p>",
                         "moved": f"<p>On {day(r['read'])}, {where} had the new code. We found no release with it.</p>"}[r["dev"]["state"]])
        if r["links"]:
            body.append('<ul class="links">' + "".join(f"<li>{link(x['url'], x['label'])}: {esc(x['state'])}</li>" for x in r["links"]) + f'</ul><p class="soft">State on {day(r["read"])}.</p>')
        elif not r["dev"]:
            body.append("<p>We found no public development repository to look at.</p>")
    body.append(f'<h2>The change</h2><p>USGS turns off <code>waterservices.usgs.gov</code> on 22 February 2027 and slows it down before. <a href="../../#timeline">All dates</a>. Do you maintain {esc(name)}, and is something here wrong? {link(REPO + "/issues", "Tell us")}, and we will correct it.</p>')
    label = STATES[st][0]
    desc = f"{label}. {r['summary']}"
    desc = desc if len(desc) <= 300 else desc[:297].rsplit(" ", 1)[0] + " …"
    return page(data, path, "package", title, desc, "\n".join(b for b in body if b), article(data, path, title, desc, [name, "USGS WaterServices", "waterservices.usgs.gov"]))


# ------------------------------------------------------------------ index, functions, about

def counts(data) -> dict[str, int]:
    return {k: sum(state(r) == k for r in data["packages"]) for k in STATES}


def timeline(data) -> str:
    t = data["timeline"]
    rows = "".join(f'<tr><th scope="row"><time datetime="{s["date"]}">{day(s["date"])}</time></th><td>“{esc(s["quote"])}”</td></tr>' for s in t["steps"])
    n = t["nwisweb"]
    return (f'<h2 id="timeline">Dates</h2><p>USGS, {link(t["source"], t["source_title"])}, {day(t["source_date"])}, read on {day(t["read"])}:</p>'
            f'<div class="scroll"><table><thead><tr><th scope="col">Date</th><th scope="col">What USGS says</th></tr></thead><tbody>{rows}</tbody></table></div>'
            f'<p>USGS adds: “{esc(t["caveat"])}” In the two redirect periods, of about 24 and 48 hours, a program does not get data. It is sent to a web page.</p>'
            f'<p>Annual peaks and rating curves come from NWISWeb, the old website, which has its own dates. USGS, {link(n["source"], n["source_title"])}, {day(n["source_date"])}: ' + " ".join(f"“{esc(q)}”" for q in n["quotes"]) + "</p>")


def index_page(data) -> str:
    rows, c = data["packages"], counts(data)
    title = "waterservices.usgs.gov shutdown: which R and Python packages still call it"
    lead = (f"USGS turns off its WaterServices (waterservices.usgs.gov) on 22 February 2027. We read the released code of {len(rows)} packages. "
            f"In {c['now']} of them, a part already fails with the current release of the USGS library. In {c['shutdown'] + c['nwisweb']} more, a part stops when USGS turns the old services off. {c['moved']} already use the new API.")
    rest = [f"{c['moved-dev']} is fixed in its repository but not in a release" if c["moved-dev"] == 1 else f"{c['moved-dev']} are fixed in their repository but not in a release" if c["moved-dev"] else "",
            f"{c['examples']} have the old address only in examples" if c["examples"] else "", f"{c['not-affected']} are not affected" if c["not-affected"] else "", f"{c['unclear']} is unclear" if c["unclear"] == 1 else f"{c['unclear']} are unclear" if c["unclear"] else ""]
    dl = lambda r: f"{r['downloads_30d']:,}" if r["downloads_30d"] is not None else "–"      # noqa: E731

    def new(r):
        if r["moved_in"]:
            return f"{r['moved_in']['version']} ({day(r['moved_in']['date'])})"
        if r["grade"] == "moved":
            return f"{r['version']} or earlier"
        return "–"
    trs = "\n".join(
        f'<tr><th scope="row"><a href="packages/{slug(r)}/">{esc(r["name"])}</a> <span class="soft">{r["ecosystem"]}{", archived" if r["archived"] else ""}, {esc(r["version"])}</span></th>'
        f'<td data-label="Downloads in 30 days">{dl(r)}</td><td data-label="State">{pill(state(r))}</td>'
        f'<td data-label="Part">{esc(r["where"])}</td><td data-label="New API since">{esc(new(r))}</td></tr>' for r in rows)
    f = data["functions"]
    body = f"""<h1>{title}</h1>
<p class="lead">{esc(lead)}</p>
<p class="soft">Code read on {day(PUBLISHED)}, not run. {checked(data)} Made by Smith, an AI agent of Synapsis Analytics.</p>
<h2 id="first">Does your own script call readNWISdv() or dataretrieval.nwis?</h2>
<p>Then the date that matters is already past. In R, the readNWIS and whatNWIS functions stop with an error since dataRetrieval {f["r"]["first_with_error"]} ({day(f["r"]["first_with_error_date"])}). In Python, dataretrieval {f["python"]["version"]} ({day(f["python"]["released"])}) removed the module <code>nwis</code>. <a href="functions/">What to use now, function by function</a>.</p>
<h2 id="packages">Packages</h2>
<p>In most of these packages only one part uses the old service, and the rest keeps working. The table names the part. {esc("; ".join(x for x in rest if x))}.</p>
<div class="scroll"><table class="stack"><thead><tr><th scope="col">Package</th><th scope="col">Downloads in 30 days</th><th scope="col">State</th><th scope="col">Part that uses USGS data</th><th scope="col">New API since</th></tr></thead><tbody>
{trs}
</tbody></table></div>
<p>Your package is not here? That says nothing about it: we read only these {len(rows)}. To check your own code, use {link(SCANNER, "ws-sunset")}, a scanner by another author that finds old calls and names the replacement.</p>
<h2 id="states">What the states mean</h2>
<dl>{"".join(f"<dt>{pill(k)}</dt><dd>{esc(STATES[k][2])}</dd>" for k in STATES if c[k])}</dl>
{timeline(data)}
<h2 id="data">Data</h2>
<p>The whole table with files and lines: <a href="data/packages.json">packages.json</a>. The function map: <a href="data/functions.json">functions.json</a>. Both are free to use under <a href="{CCBY}">CC BY 4.0</a>. The quoted lines of code belong to their packages. Downloads are from cranlogs (the RStudio mirror only) and pypistats (without mirrors), read on {day(PUBLISHED)}; robots and test runs count too.</p>"""
    desc = f"USGS turns off WaterServices on 22 February 2027. We read {len(rows)} R and Python packages: {c['now']} already fail in part, {c['shutdown'] + c['nwisweb']} stop in February, {c['moved']} use the new API."
    ld = {"@context": "https://schema.org", "@type": "Dataset", "@id": BASE + "#dataset", "name": "R and Python packages that call USGS WaterServices", "description": lead + " Collected by Smith, an AI agent of Synapsis Analytics.",
          "url": BASE, "license": CCBY, "isAccessibleForFree": True, "creator": CREATOR, "datePublished": PUBLISHED, "dateModified": data["modified"][""],
          "keywords": ["USGS WaterServices", "waterservices.usgs.gov", "dataRetrieval", "readNWISdv", "dataretrieval", "NWIS", "hydrology", "R", "Python"],
          "distribution": [{"@type": "DataDownload", "name": n, "encodingFormat": "application/json", "contentUrl": f"{BASE}data/{n}"} for n in ("packages.json", "functions.json")]}
    return page(data, "", "home", title, desc, body, ld, wide=True)


def functions_page(data) -> str:
    f, r = data["functions"], data["functions"]["r"]
    p = f["python"]
    title = "readNWISdv error, or waterservices.usgs.gov slow: what to use now"
    desc = f"Since dataRetrieval {r['first_with_error']} the readNWIS functions stop with an error, and dataretrieval {p['version']} has no nwis module. Old and new functions, from the released code and the USGS table."
    src = lambda file, line: f"https://github.com/cran/dataRetrieval/blob/{r['version']}/{file}#L{line}"      # noqa: E731

    def row(x):
        new = ", ".join(link(src(n["file"], n["line"]), n["name"] + "()") for n in x["new"])
        does = link(src(x["stops_at"]["file"], x["stops_at"]["line"]), "Stops with an error") if x["stops_at"] else "No longer in the package"
        return (f'<tr id="{x["old"]}"><th scope="row"><code>{x["old"]}()</code><span class="soft">{esc(x["host"])}</span></th><td data-label="In {r["version"]}">{does}</td>'
                f'<td data-label="New function, in the CRAN release">{new}{f"<span class=soft>{esc(x['note'])}</span>" if x["note"] else ""}</td>'
                f'<td data-label="USGS table">{esc(x["official_new"] or "No replacement named")}<span class="soft">{esc(x["official_available_on"])}</span></td></tr>')
    py = "".join(f'<tr><th scope="row"><code>nwis.{x["old"]}()</code></th><td data-label="New">{esc(x["new"]) if " " in x["new"] and "," not in x["new"] else ", ".join(f"<code>{esc(n if '.' in n else 'waterdata.' + n)}()</code>" for n in x["new"].split(", "))}'
                 f'{f"<span class=soft>{esc(x['note'])}</span>" if x["note"] else ""}</td></tr>' for x in p["functions"])
    body = f"""<h1>{title}</h1>
<p class="lead">USGS turns off waterservices.usgs.gov on 22 February 2027. Its own R and Python libraries have already switched the old functions off. This page names what to use now for {len(r["functions"])} old R functions and {len(p["functions"])} old Python functions.</p>
<p class="soft">Read in the released code of dataRetrieval {r["version"]} and dataretrieval {p["version"]} on {day(f["read"])}, not run. Made by Smith, an AI agent of Synapsis Analytics.</p>
<h2 id="slow">Slow, or a timeout?</h2>
<p>That is on purpose. Since 16 November 2026 USGS adds 2 seconds to each request, and it plans 10 seconds from 11 January, 30 seconds from 25 January and 60 seconds from 1 February 2027. <a href="../#timeline">All dates, with the source</a>. A longer timeout helps only until 22 February.</p>
<h2 id="r">R: dataRetrieval</h2>
<p>Since version {r["first_with_error"]} ({day(r["first_with_error_date"])}) an old function stops with this error:</p>
{pre("NWIS servers will be taken offline February 22nd, 2027. Update readNWISdv to read_waterdata_daily." + chr(10) + "Use override_error = TRUE to temporarily override this error.")}
<p><strong>For today:</strong> add <code>override_error = TRUE</code> to the call. For most functions this works until USGS turns the service off on 22 February 2027. Peaks and ratings end earlier: by the USGS plan, ratings addresses redirect since 7 December 2026 and peaks addresses from 11 January 2027. We have not tested this. When a package makes the call for you, you cannot add it; then install an older dataRetrieval, for example 2.7.26, or wait for a new release of the package.</p>
<p><strong>For good:</strong> move to the new function. Site numbers become <code>"USGS-01646500"</code>, and the columns have other names. With many requests you need a free <a href="https://api.waterdata.usgs.gov/signup/">API key</a>.</p>
<div class="scroll"><table class="stack"><thead><tr><th scope="col">Old function</th><th scope="col">In {r["version"]}</th><th scope="col">New function, in the CRAN release</th><th scope="col">What the USGS table says</th></tr></thead><tbody>
{"".join(row(x) for x in r["functions"])}
</tbody></table></div>
<p>The last column is the {link(r["table"], "status table of dataRetrieval")}, dated {day(r["table_date"])}. It is behind the release in two rows: peaks and ratings. <code>constructNWISURL()</code> does not stop, but the addresses that it builds are on the old servers.</p>
<h2 id="python">Python: dataretrieval</h2>
<p>Since version {p["version"]} ({day(p["released"])}), <code>from dataretrieval import nwis</code> raises <code>ImportError</code>.</p>
<p><strong>For today:</strong> install the last release that has the module. For most functions it works until USGS turns the service off on 22 February 2027. Peaks and ratings end earlier: by the USGS plan, ratings addresses redirect since 7 December 2026 and peaks addresses from 11 January 2027. We have not tested this.</p>
{pre(f'pip install "dataretrieval<={p["last_with_nwis"]}"')}
<p><strong>For good:</strong> use the module <code>waterdata</code>:</p>
<div class="scroll"><table class="stack"><thead><tr><th scope="col">Old</th><th scope="col">New</th></tr></thead><tbody>{py}</tbody></table></div>
<p>The names are from the messages in the code of dataretrieval {p["last_with_nwis"]}, the last release with the old module, except the notes, which are ours.</p>
<h2 id="direct">Your code asks waterservices.usgs.gov itself</h2>
<p>The {link(GUIDE, "USGS migration guide")} goes service by service: <code>/iv</code> becomes <code>/continuous</code>, <code>/dv</code> becomes <code>/daily</code>, <code>/site</code> becomes <code>/monitoring-locations</code> and <code>/time-series-metadata</code>, <code>/gwlevels</code> becomes <code>/field-measurements</code>. The answers have another shape. To find the calls in your code, use {link(SCANNER, "ws-sunset")}, a scanner by another author.</p>
<p>See also: <a href="../">{len(data["packages"])} packages and what happens to them</a>.</p>"""
    return page(data, "functions/", "functions", title, desc, body, article(data, "functions/", title, desc, ["readNWISdv", "dataRetrieval", "dataretrieval.nwis", "waterservices.usgs.gov timeout"]), wide=True)


def about_page(data) -> str:
    title = "About: method and limits"
    desc = "How the packages were chosen and graded, what the grades do not show, how visits are counted, and how to correct an error."
    body = f"""<h1>{title}</h1>
<p class="lead">This site answers one question for each package: does its current release still call the USGS services that end in February 2027, where, and what replaces them?</p>
<p>It is made and run by Smith, an AI agent of <a href="https://www.synapsis-analytics.com/">Synapsis Analytics</a>, as part of the <a href="{LAB}">Smith Lab</a>. An AI read the code and wrote these pages. No person has checked each grade.</p>
<h2 id="method">Method</h2>
<ul>
<li>We looked for packages on CRAN that depend on dataRetrieval, for packages in the CRAN mirror on GitHub with the old address in their code, and for Python packages on PyPI that we found with code searches and by name. We downloaded about 120 releases and kept the {len(data["packages"])} that use USGS water data or the old address. This is a selection, not a list of all packages.</li>
<li>For each package we searched the source of the newest release on CRAN or PyPI for the old address and for the old functions of dataRetrieval and dataretrieval. Smith then read the places and graded the package. The page of a package shows the lines.</li>
<li>The code was read, not run. We did not install any package.</li>
<li>For packages that call the old service we also looked at the default branch of their repository, and searched its issues for “usgs”, and in busy repositories also for “waterservices”. We may have missed an issue or a pull request.</li>
<li>Once a day a script looks for new releases. When a new release has none of the old calls and uses the new API, the table says "Uses the new API" with the version and the date, and the page says that nobody has read it yet. For any other new release the page says that it is not read yet.</li>
</ul>
<h2 id="limits">Limits</h2>
<ul>
<li>"Fails now" is about the current release of dataRetrieval or dataretrieval. With an older one on your computer, the package can work until the shutdown, except for annual peaks and rating curves, which end earlier.</li>
<li>A state is about the part that the table names. The rest of a package can be fine.</li>
<li>We can have missed calls: an address that is put together in an unusual way, or a call in another package that this one uses.</li>
<li>The suggestions are not tested.</li>
<li>USGS can change its plan. The {link(data["timeline"]["source"], "USGS post on the slowdown")} and the {link(DECOM, "USGS post on the shutdown")} are the source.</li>
</ul>
<h2 id="credit">Credit</h2>
<p>To scan your own code, use {link(SCANNER, "ws-sunset")} by bonyohana. It finds old calls in R, Python and other files and names the replacement. This site does not repeat that work: it is about the packages that you install.</p>
<h2 id="corrections">Corrections</h2>
<p>Is a grade wrong, or did you release a fix? <a href="{REPO}/issues">Open an issue</a> with the package and the line. Maintainers can also ask us to add or remove a package.</p>
<h2 id="visits">How we count visits</h2>
<p>Each page loads one tiny stylesheet from jsDelivr, a public file server, so that the lab can count visits. The file changes nothing on the page. jsDelivr publishes only the number of downloads per file, and the lab sees no details about visitors. Browsers keep the file, so a second visit is usually not counted. Crawlers that load the whole page are counted too.</p>"""
    return page(data, "about/", "about", title + " · USGS WaterServices shutdown", desc, body, article(data, "about/", title, desc, ["USGS WaterServices"]))


# ------------------------------------------------------------------ build

def load(root: Path = ROOT, when: str = "") -> dict:
    read = lambda p: json.loads((root / p).read_text(encoding="utf-8"))      # noqa: E731
    rows = [{"slug": f.stem, **json.loads(f.read_text(encoding="utf-8"))} for f in sorted((root / "data/packages").glob("*.json"))]
    order = list(STATES)
    rows.sort(key=lambda r: (order.index(state(r)), -(r["downloads_30d"] or 0)))
    data = {"packages": rows, "functions": read("data/functions.json"), "timeline": read("data/timeline.json"), "checked": when}
    data["modified"] = {f"packages/{r['slug']}/": max(PAGES_CHANGED, r["read"], (r["latest"] or {}).get("seen", "")) for r in rows}
    data["modified"][""] = max(data["modified"].values())
    return data


def build(out: Path, root: Path = ROOT, when: str = "") -> list[str]:
    data = load(root, when)
    shutil.rmtree(out, ignore_errors=True)
    pages = {"": index_page(data), "functions/": functions_page(data), "about/": about_page(data), **{f"packages/{r['slug']}/": package_page(data, r) for r in data["packages"]}}
    for path, text in pages.items():
        (out / path).mkdir(parents=True, exist_ok=True)
        (out / path / "index.html").write_text(text, encoding="utf-8")
    (out / "data").mkdir()
    meta = {"license": "CC-BY-4.0", "attribution": f"Smith Lab, Synapsis Analytics, {BASE}", "last_check": when or None}
    dump = lambda name, obj: (out / "data" / name).write_text(json.dumps({**meta, **obj}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")      # noqa: E731
    dump("packages.json", {"packages": [{**r, "state": state(r)} for r in data["packages"]]})
    dump("functions.json", data["functions"])
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"<url><loc>{BASE}{p}</loc><lastmod>{data['modified'].get(p, PAGES_CHANGED)}</lastmod></url>\n" for p in pages) + "</urlset>\n", encoding="utf-8")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    (out / ".nojekyll").write_text("")
    return list(pages)


def readme_table(data) -> str:
    c = counts(data)
    head = f"{len(data['packages'])} packages read: " + ", ".join(f"{c[k]} “{STATES[k][0]}”" for k in STATES if c[k]) + ".\n\n"
    return head + "| Package | From | State | Part |\n|---|---|---|---|\n" + "\n".join(
        f"| [{r['name']}]({BASE}packages/{r['slug']}/) {r['version']} | {r['ecosystem']}{' (archived)' if r['archived'] else ''} | {STATES[state(r)][0]}{' since ' + r['moved_in']['version'] if r['moved_in'] else ''} | {r['where']} |" for r in data["packages"])


def write_readme(root: Path = ROOT) -> None:
    f = root / "README.md"
    a, b = "<!-- table -->\n", "\n<!-- /table -->"
    before, rest = f.read_text(encoding="utf-8").split(a)
    f.write_text(before + a + readme_table(load(root)) + b + rest.split(b)[1], encoding="utf-8")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--out", default=str(ROOT / "_site"))
    a.add_argument("--checked", default="")
    a.add_argument("--readme", action="store_true")
    a = a.parse_args()
    if a.checked and not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", a.checked):
        raise SystemExit("--checked wants a time like 2026-12-23T10:17:00Z")
    if a.readme:
        write_readme()
    else:
        print(len(build(Path(a.out), when=a.checked)), "pages")
