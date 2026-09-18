#!/usr/bin/env python3
"""Analyze OSM highway extract and list route-relevant ways."""

from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data/derived/_osm_shiroyama_highways.json"

KEYWORDS = re.compile(r"城山|岩国城|ロープ|登山|吉香|紅葉|天守")


def way_length_m(geom: list[dict]) -> float:
    total = 0.0
    for i in range(1, len(geom)):
        lat1, lon1 = geom[i - 1]["lat"], geom[i - 1]["lon"]
        lat2, lon2 = geom[i]["lat"], geom[i]["lon"]
        dy = (lat2 - lat1) * 111_320
        dx = (lon2 - lon1) * 111_320 * math.cos(math.radians((lat1 + lat2) / 2))
        total += math.hypot(dx, dy)
    return total


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_INPUT
    data = json.loads(path.read_text(encoding="utf-8"))
    ways = [e for e in data["elements"] if e["type"] == "way"]

    print("=== named / keyword tags ===")
    for w in ways:
        tags = w.get("tags", {})
        blob = " ".join(str(v) for v in tags.values())
        if KEYWORDS.search(blob):
            g = w.get("geometry", [])
            print(
                w["id"],
                tags.get("highway"),
                tags.get("name"),
                f"{way_length_m(g):.0f}m",
                f"({g[0]['lat']:.5f},{g[0]['lon']:.5f})->({g[-1]['lat']:.5f},{g[-1]['lon']:.5f})",
            )

    print("\n=== long ways on mountain (unclassified/service/track/path), >=400m ===")
    rows = []
    for w in ways:
        tags = w.get("tags", {})
        hw = tags.get("highway", "")
        if hw not in ("unclassified", "service", "track", "path", "footway", "tertiary"):
            continue
        g = w.get("geometry", [])
        if len(g) < 5:
            continue
        length = way_length_m(g)
        if length < 400:
            continue
        mid = g[len(g) // 2]
        if not (34.159 <= mid["lat"] <= 34.173 and 132.148 <= mid["lon"] <= 132.163):
            continue
        rows.append((length, w["id"], hw, tags.get("name"), tags.get("surface"), mid["lat"], mid["lon"]))
    for row in sorted(rows, reverse=True):
        print(
            f"{row[0]:6.0f}m id={row[1]} hw={row[2]} name={row[3]!r} surface={row[4]} mid=({row[5]:.5f},{row[6]:.5f})"
        )

    print("\n=== paved/asphalt ways on slope (mid in mountain box), >=250m ===")
    slope_rows = []
    for w in ways:
        tags = w.get("tags", {})
        surface = tags.get("surface", "")
        hw = tags.get("highway", "")
        paved = surface in ("asphalt", "paved", "concrete", "compacted")
        major = hw in ("primary", "secondary", "tertiary", "trunk", "motorway")
        if not paved and not (major and surface == "paved"):
            continue
        g = w.get("geometry", [])
        length = way_length_m(g)
        if length < 250:
            continue
        mid = g[len(g) // 2]
        if not (34.155 <= mid["lat"] <= 34.173 and 132.145 <= mid["lon"] <= 132.163):
            continue
        slope_rows.append(
            (length, w["id"], hw, tags.get("name"), surface, mid["lat"], mid["lon"])
        )
    for row in sorted(slope_rows, reverse=True):
        print(
            f"{row[0]:6.0f}m id={row[1]} hw={row[2]} name={row[3]!r} surface={row[4]} mid=({row[5]:.5f},{row[6]:.5f})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
