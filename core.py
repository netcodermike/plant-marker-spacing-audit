"""Audit planar garden marker clearances with exact integer-distance comparisons."""

from collections import defaultdict
from decimal import Decimal


def millimeters(value, label, low, high):
    if type(value) not in (int, Decimal):
        raise ValueError(f"{label} must be a decimal number")
    number = Decimal(value)
    if not number.is_finite() or not low <= number <= high or number.quantize(Decimal("0.001")) != number:
        raise ValueError(f"{label} must be between {low} and {high} meters at millimeter resolution")
    return int(number * 1000)


def analyze(data):
    clearance = millimeters(data.get("clearance_m"), "clearance_m", Decimal("0.001"), 10_000)
    markers = data.get("markers")
    if not isinstance(markers, list) or len(markers) > 500:
        raise ValueError("markers must be a list of at most 500 points")
    seen = set()
    points = []
    for marker in markers:
        if not isinstance(marker, dict):
            raise ValueError("every marker must be an object")
        name = marker.get("id")
        if not isinstance(name, str) or not name.strip() or len(name) > 60 or not name.isprintable() or name in seen:
            raise ValueError("each marker needs a distinct, printable id of up to 60 characters")
        seen.add(name)
        points.append((name, millimeters(marker.get("x_m"), "x_m", -100_000, 100_000),
                       millimeters(marker.get("y_m"), "y_m", -100_000, 100_000)))

    grid = defaultdict(list)
    matches = []
    for name, x, y in points:
        cx, cy = x // clearance, y // clearance
        for i in range(cx - 1, cx + 2):
            for j in range(cy - 1, cy + 2):
                for other, ox, oy in grid.get((i, j), ()):
                    distance_squared = (x - ox) ** 2 + (y - oy) ** 2
                    if distance_squared < clearance ** 2:
                        first, second = sorted((name, other))
                        matches.append((distance_squared, first, second))
        grid[cx, cy].append((name, x, y))

    pairs = []
    groups = {}
    for squared, first, second in sorted(matches):
        meters = Decimal(squared).sqrt() / 1000
        shortfall = Decimal(clearance) / 1000 - meters
        pairs.append({"first": first, "second": second, "distance_m": float(meters),
                      "shortfall_m": float(shortfall), "squared_distance_mm2": squared})
        for name, other in ((first, second), (second, first)):
            if name not in groups:
                groups[name] = {"id": name, "count": 0, "closest_id": other, "closest_distance_m": float(meters)}
            groups[name]["count"] += 1
    by_marker = sorted(groups.values(), key=lambda row: (-row["count"], row["closest_distance_m"], row["id"]))
    return {"marker_count": len(points), "clearance_m": clearance / 1000, "pairs": pairs, "by_marker": by_marker}


def render(report, show_markers=False):
    pairs = report["pairs"]
    lines = [f'{report["marker_count"]} markers | clearance {report["clearance_m"]:g} m',
             f'{len(pairs)} pairs below clearance', ""]
    for row in pairs[:12]:
        lines.append(f'{row["first"]} / {row["second"]}'
                     f'   {row["distance_m"]:.5g} m   short {row["shortfall_m"]:.5g} m')
    if len(pairs) > 12:
        lines.append(f"... {len(pairs) - 12} more pairs in --json.")
    if show_markers:
        lines.extend(("", "Markers by clearance conflict count"))
        for row in report["by_marker"]:
            lines.append(f'{row["id"]}: {row["count"]} | nearest {row["closest_id"]} at {row["closest_distance_m"]:.5g} m')
        if not report["by_marker"]:
            lines.append("None")
    return "\n".join(lines)
