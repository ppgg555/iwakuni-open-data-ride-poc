#!/usr/bin/env python3
"""Fetch OSM highway ways in a bounding box via Overpass API."""

from __future__ import annotations

import json
import sys
import urllib.parse
import urllib.request

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
# Shiroyama climb + Kikko / Koyo valley approaches
DEFAULT_BBOX = (34.152, 132.138, 34.175, 132.168)  # south, west, north, east


def build_query(bbox: tuple[float, float, float, float]) -> str:
    s, w, n, e = bbox
    return f"""
[out:json][timeout:90];
(
  way["highway"]({s},{w},{n},{e});
);
out geom tags;
"""


def fetch(bbox: tuple[float, float, float, float]) -> dict:
    query = build_query(bbox)
    data = urllib.parse.urlencode({"data": query}).encode("utf-8")
    req = urllib.request.Request(
        OVERPASS_URL,
        data=data,
        method="POST",
        headers={
            "User-Agent": "iwakuni-open-data-ride-poc/0.1 (local PoC script)",
            "Accept": "application/json",
            "Content-Type": "application/x-www-form-urlencoded",
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.load(resp)


def main() -> int:
    out_path = sys.argv[1] if len(sys.argv) > 1 else "data/derived/_osm_shiroyama_highways.json"
    result = fetch(DEFAULT_BBOX)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    elements = result.get("elements", [])
    print(f"Wrote {len(elements)} elements to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
