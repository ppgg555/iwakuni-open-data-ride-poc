#!/usr/bin/env python3
"""List 2nd/3rd regional mesh codes covering a bbox (for GSI DEM download planning)."""

from __future__ import annotations

from latlon_to_mesh import mesh_codes

# Same bbox as route-candidates.md (Shiroyama)
BBOX = (34.158, 132.145, 34.175, 132.168)  # south, west, north, east
GRID = 8


def main() -> None:
    s, w, n, e = BBOX
    second: set[str] = set()
    third: set[str] = set()
    for i in range(GRID + 1):
        for j in range(GRID + 1):
            lat = s + (n - s) * i / GRID
            lon = w + (e - w) * j / GRID
            _, sec, th = mesh_codes(lat, lon)
            second.add(sec)
            third.add(th)
    print("bbox", BBOX)
    print("2nd meshes (download unit for DEM5A zip):", " ".join(sorted(second)))
    print("3rd mesh count:", len(third))


if __name__ == "__main__":
    main()
