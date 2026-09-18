#!/usr/bin/env python3
"""Export selected OSM way IDs from a Overpass JSON extract to GeoJSON."""

from __future__ import annotations

import json
import math
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def way_length_m(geom: list[dict]) -> float:
    total = 0.0
    for i in range(1, len(geom)):
        lat1, lon1 = geom[i - 1]["lat"], geom[i - 1]["lon"]
        lat2, lon2 = geom[i]["lat"], geom[i]["lon"]
        dy = (lat2 - lat1) * 111_320
        dx = (lon2 - lon1) * 111_320 * math.cos(math.radians((lat1 + lat2) / 2))
        total += math.hypot(dx, dy)
    return total


def load_ways(path: Path) -> dict[int, dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {e["id"]: e for e in data["elements"] if e["type"] == "way"}


def merge_ways(ways: dict[int, dict], way_ids: list[int]) -> tuple[list[list[float]], dict]:
    features = []
    coords: list[list[float]] = []
    props = {"osm_way_ids": way_ids, "segments": []}
    for wid in way_ids:
        w = ways[wid]
        seg = [[p["lon"], p["lat"]] for p in w["geometry"]]
        tags = w.get("tags", {})
        seg_len = way_length_m(w["geometry"])
        props["segments"].append(
            {
                "osm_way_id": wid,
                "highway": tags.get("highway"),
                "name": tags.get("name"),
                "surface": tags.get("surface"),
                "length_m": round(seg_len, 1),
            }
        )
        if coords and seg[0] == coords[-1]:
            coords.extend(seg[1:])
        elif coords and seg[-1] == coords[-1]:
            coords.extend(reversed(seg[:-1]))
        else:
            if coords:
                coords.extend(seg)
            else:
                coords = seg
    props["length_m"] = round(way_length_m([{"lat": c[1], "lon": c[0]} for c in coords]), 1)
    if coords:
        props["start"] = {"lon": coords[0][0], "lat": coords[0][1]}
        props["end"] = {"lon": coords[-1][0], "lat": coords[-1][1]}
    feature = {
        "type": "Feature",
        "properties": props,
        "geometry": {"type": "LineString", "coordinates": coords},
    }
    return coords, feature


def main() -> int:
    extract = ROOT / "data/derived/_osm_shiroyama_highways.json"
    ways = load_ways(extract)

    routes = [
        (
            "route-candidate-01-summit-wide-road",
            [119009821],
            "山頂付近の舗装広路（ロープウェイ山頂駅付近〜岩国城方面。OSM: unclassified）",
        ),
        (
            "route-candidate-02-east-slope-climb-path",
            [118926215],
            "城山東側の登坂ルート（OSM: path。山道・徒歩向け。PoCでは登坂体験の形状参考）",
        ),
    ]

    for slug, way_ids, label in routes:
        _, feature = merge_ways(ways, way_ids)
        feature["properties"]["length_m"] = sum(s["length_m"] for s in feature["properties"]["segments"])
        feature["properties"]["label"] = label
        feature["properties"]["source"] = "OpenStreetMap"
        feature["properties"]["license"] = "ODbL 1.0 (© OpenStreetMap contributors)"
        feature["properties"]["retrieved"] = str(date.today())

        out = ROOT / f"data/derived/{slug}.geojson"
        collection = {"type": "FeatureCollection", "features": [feature]}
        out.write_text(json.dumps(collection, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Wrote {out} ({feature['properties']['length_m']} m)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
