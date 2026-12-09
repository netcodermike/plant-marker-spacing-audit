"""Exercise the documented CLI with a real fixture and targeted edge cases."""

import json
from decimal import Decimal
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from core import analyze, render

ROOT = Path(__file__).resolve().parent


def invoke(path):
    return subprocess.run([sys.executable, "-X", "utf8", "app.py", str(path), "--json"], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8", timeout=15)


def rejects(payload):
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "bad.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        result = invoke(path)
        assert result.returncode == 2 and "error:" in result.stderr.lower(), result


sample = invoke("sample.json")
assert sample.returncode == 0, sample.stderr
report = json.loads(sample.stdout)
rejects([])

assert [(row["first"], row["second"]) for row in report["pairs"]] == [
    ("Basil", "Thyme"), ("Fennel", "Welsh Onion"), ("Sage", "Welsh Onion"), ("Chives", "Dill")
]
assert [row["squared_distance_mm2"] for row in report["pairs"]] == [40000, 102500, 125000, 200000]
left = {"id": "left", "x_m": Decimal("-.001"), "y_m": 0}
right = {"id": "right", "x_m": 0, "y_m": 0}
assert analyze({"clearance_m": Decimal(".001"), "markers": [left, right]})["pairs"] == []
assert analyze({"clearance_m": Decimal(".002"), "markers": [right, left]})["pairs"][0]["distance_m"] == .001
assert analyze({"clearance_m": 1, "markers": [right, dict(right, id="same point")]})["pairs"][0]["distance_m"] == 0
assert report["by_marker"][0] == {"id": "Welsh Onion", "count": 2, "closest_id": "Fennel",
                                  "closest_distance_m": report["pairs"][1]["distance_m"]}
assert sum(row["count"] for row in report["by_marker"]) == 2 * len(report["pairs"])
assert analyze({"clearance_m": Decimal(".001"), "markers": [left, right]})["by_marker"] == []

north, south = "long garden marker label north", "long garden marker label south"
long_ids = analyze({"clearance_m": 1, "markers": [dict(left, id=north), dict(right, id=south)]})
assert f"{north} / {south}" in render(long_ids)
assert f"{north}: 1 | nearest {south}" in render(long_ids, show_markers=True)
rejects({"clearance_m": 1, "markers": [right, right]})
rejects({"clearance_m": 1, "markers": [{"id": "b", "x_m": 0.0001, "y_m": 0}]})

print("Synthetic sample and edge cases passed.")
