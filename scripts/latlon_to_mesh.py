#!/usr/bin/env python3
"""Convert WGS84 lat/lon to Japanese regional mesh codes (1st–3rd)."""

from __future__ import annotations


def mesh_codes(lat: float, lon: float) -> tuple[int, str, str]:
    """Return (1st, 2nd, 3rd) mesh code strings."""
    lat_min = lat * 60.0
    lon_min = lon * 60.0
    p = int(lat_min // 40)
    q = int(lon_min // 60) - 100
    first = p * 100 + q

    r = int((lat_min - p * 40) // 5)
    s = int((lon_min - (int(lon_min // 60) * 60)) // 7.5)
    second = f"{first}{r}{s}"

    t = int((lat_min - p * 40 - r * 5) // 0.5)
    u = int((lon_min - (int(lon_min // 60) * 60) - s * 7.5) // 0.75)
    third = f"{second}{t}{u}"
    return first, second, third


if __name__ == "__main__":
    points = [
        ("route01_start", 34.168097, 132.158516),
        ("route01_end", 34.171518, 132.155369),
        ("route02_start", 34.158130, 132.167426),
        ("route02_end", 34.165939, 132.166356),
        ("castle_ref", 34.167722, 132.156194),
    ]
    for label, lat, lon in points:
        print(label, lat, lon, "->", mesh_codes(lat, lon))
