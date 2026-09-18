#!/usr/bin/env python3
"""Probe GSI getelevation API across a bbox; summarize hsrc (DEM product used)."""

from __future__ import annotations

import json
import urllib.parse
import urllib.request

BBOX = (34.158, 132.145, 34.175, 132.168)  # south, west, north, east
STEPS = 5


def elevation(lat: float, lon: float) -> tuple[float | None, str | None]:
    q = urllib.parse.urlencode(
        {"lat": lat, "lon": lon, "outtype": "JSON"},
    )
    req = urllib.request.Request(
        f"https://cyberjapandata2.gsi.go.jp/general/dem/scripts/getelevation.php?{q}",
        headers={"User-Agent": "iwakuni-open-data-ride-poc/0.1"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    return data.get("elevation"), data.get("hsrc")


def main() -> None:
    s, w, n, e = BBOX
    hsrc_counts: dict[str, int] = {}
    samples = []
    for i in range(STEPS):
        for j in range(STEPS):
            lat = s + (n - s) * i / (STEPS - 1)
            lon = w + (e - w) * j / (STEPS - 1)
            elev, hsrc = elevation(lat, lon)
            hsrc = hsrc or "unknown"
            hsrc_counts[hsrc] = hsrc_counts.get(hsrc, 0) + 1
            samples.append((lat, lon, elev, hsrc))
    print("bbox", BBOX)
    print("hsrc summary", hsrc_counts)
    print("min/max elevation", min(s[2] for s in samples if s[2] is not None), max(s[2] for s in samples if s[2] is not None))
    print("--- route-relevant points ---")
    for label, lat, lon in [
        ("castle_ref", 34.167722, 132.156194),
        ("route01_start", 34.168097, 132.158516),
        ("route02_end", 34.165939, 132.166356),
    ]:
        elev, hsrc = elevation(lat, lon)
        print(label, elev, hsrc)


if __name__ == "__main__":
    main()
