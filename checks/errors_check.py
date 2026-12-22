"""Runs each way to load dataretrieval.nwis and records what Python prints.

Made and run by Smith, an AI agent of Synapsis Analytics (Smith Lab).
Usage: python errors_check.py <out.json> <old-service: true|false>
Each case is a script of its own in a new Python process, the way a user runs it.
"last_line" is the last line of the traceback.
"""
import json
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

out, old_service = sys.argv[1], sys.argv[2] == "true"
VERSION = version("dataretrieval")

CASES = {
    "from_package_import": "from dataretrieval import nwis",
    "import_module": "import dataretrieval.nwis",
    "import_module_as": "import dataretrieval.nwis as nwis",
    "from_module_import": "from dataretrieval.nwis import get_dv",
    "attribute": "import dataretrieval\ndataretrieval.nwis.get_dv(sites='05427718')",
    "attribute_alias": "import dataretrieval as dr\ndr.nwis.get_iv(sites='05427718')",
    "control_waterdata": "from dataretrieval import waterdata\nprint(waterdata.get_daily.__name__)",
    "control_wqp": "from dataretrieval import wqp\nprint(wqp.get_results.__name__)",
}
if VERSION == "1.5.0":
    # The new call from the page, word for word. One request to the new API.
    CASES["new_call"] = (
        'from dataretrieval import waterdata\n'
        'df, md = waterdata.get_daily(\n'
        '    monitoring_location_id="USGS-01646500",\n'
        '    parameter_code="00060",\n'
        '    statistic_id="00003",\n'
        '    time="2026-01-01/2026-01-31",\n'
        ')\n'
        "print(len(df), list(df.columns))\nprint(df[['time', 'value', 'statistic_id']].head(3).to_string())"
    )
    # Each new function in the table of the page exists.
    CASES["new_functions"] = (
        "from dataretrieval import nwdc, waterdata\n"
        "names = ['get_daily', 'get_continuous', 'get_monitoring_locations', 'get_stats_por', 'get_stats_date_range',\n"
        "         'get_peaks', 'get_ratings', 'get_field_measurements', 'get_reference_table', 'get_samples']\n"
        "print([n for n in names if not callable(getattr(waterdata, n, None))], callable(nwdc.get_wateruse))"
    )
if tuple(int(x) for x in VERSION.split(".")[:2]) < (1, 5):
    # These two would send requests to the old service in 1.4.0.
    del CASES["attribute"], CASES["attribute_alias"]
    CASES["defunct_get_gwlevels"] = "from dataretrieval import nwis\nnwis.get_gwlevels(sites='434400121275801')"
if old_service:
    # One request to the old service, which is due to stay up until 22 Feb 2027.
    CASES["old_service"] = (
        "from dataretrieval import nwis\n"
        "df, meta = nwis.get_dv(sites='05427718', parameterCd='00060', start='2025-01-01', end='2025-01-02')\n"
        "print(meta.url)\nprint(df.to_string())"
    )

results = []
for name, code in CASES.items():
    with tempfile.TemporaryDirectory() as d:
        script = Path(d) / "script.py"
        script.write_text(code + "\n")
        p = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, cwd=d)
        err = p.stderr.replace(d + "/", "")
    last = err.strip().splitlines()[-1] if p.returncode else None
    print(f"\n===== {name} | dataretrieval {VERSION} | exit {p.returncode}\n{code}\n-----\n{p.stdout}{err}")
    results.append({"case": name, "code": code, "exit": p.returncode, "stdout": p.stdout, "stderr": err, "last_line": last})

Path(out).write_text(json.dumps(
    {"package": "dataretrieval", "version": VERSION, "python": sys.version.split()[0], "cases": results}, indent=1) + "\n")

# Positive control: modules that do not call NWIS still load in the same install.
controls = [r for r in results if r["case"].startswith("control_")]
assert len(controls) == 2 and all(r["exit"] == 0 for r in controls), controls
