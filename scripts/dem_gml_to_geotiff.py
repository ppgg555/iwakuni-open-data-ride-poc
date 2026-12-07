#!/usr/bin/env python3
"""
Merge GSI FG-GML DEM5A tiles (3rd mesh XML) into a single GeoTIFF (WGS84, EPSG:4326).

Requires: numpy, tifffile (pip install tifffile)
"""

from __future__ import annotations

import json
import re
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import tifffile

ROOT = Path(__file__).resolve().parents[1]
NODATA = -9999.0

# PoC clip (optional); set None to use full tile union
CLIP_BBOX = (34.158, 132.145, 34.175, 132.168)  # south, west, north, east


@dataclass
class DemTile:
    path: Path
    mesh: str
    south: float
    west: float
    north: float
    east: float
    data: np.ndarray  # shape (nrow, ncol), row 0 = north (+x-y)

    @property
    def nrow(self) -> int:
        return int(self.data.shape[0])

    @property
    def ncol(self) -> int:
        return int(self.data.shape[1])

    @property
    def pixel_lat(self) -> float:
        return (self.north - self.south) / self.nrow

    @property
    def pixel_lon(self) -> float:
        return (self.east - self.west) / self.ncol


def parse_dem_gml(path: Path) -> DemTile:
    text = path.read_text(encoding="utf-8")
    mesh = re.search(r"<mesh>(\d+)</mesh>", text)
    if not mesh:
        raise ValueError(f"mesh not found: {path}")
    lc = re.search(r"<gml:lowerCorner>([^<]+)</gml:lowerCorner>", text)
    uc = re.search(r"<gml:upperCorner>([^<]+)</gml:upperCorner>", text)
    hi = re.search(r"<gml:high>([^<]+)</gml:high>", text)
    if not (lc and uc and hi):
        raise ValueError(f"bounds/grid not found: {path}")
    lat0, lon0 = map(float, lc.group(1).split())
    lat1, lon1 = map(float, uc.group(1).split())
    gx, gy = map(int, hi.group(1).split())
    ncol, nrow = gx + 1, gy + 1

    m = re.search(r"<gml:tupleList>\s*(.*?)\s*</gml:tupleList>", text, re.DOTALL)
    if not m:
        raise ValueError(f"tupleList not found: {path}")
    values: list[float] = []
    for line in m.group(1).strip().splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split(",")
        values.append(float(parts[-1]))
    expected = nrow * ncol
    if len(values) > expected:
        raise ValueError(f"{path}: expected at most {expected} values, got {len(values)}")
    if len(values) < expected:
        values.extend([NODATA] * (expected - len(values)))

    # sequenceRule +x-y: row 0 is north
    arr = np.array(values, dtype=np.float32).reshape(nrow, ncol)
    return DemTile(
        path=path,
        mesh=mesh.group(1),
        south=lat0,
        west=lon0,
        north=lat1,
        east=lon1,
        data=arr,
    )


def iter_gml_from_zips(zip_paths: list[Path], extract_dir: Path) -> list[Path]:
    xml_paths: list[Path] = []
    for zp in zip_paths:
        sub = extract_dir / zp.stem
        sub.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zp) as zf:
            zf.extractall(sub)
        xml_paths.extend(sorted(sub.glob("*.xml")))
    return xml_paths


def merge_tiles(tiles: list[DemTile], clip: tuple[float, float, float, float] | None) -> tuple[np.ndarray, dict]:
    if not tiles:
        raise ValueError("no tiles")

    south = min(t.south for t in tiles)
    west = min(t.west for t in tiles)
    north = max(t.north for t in tiles)
    east = max(t.east for t in tiles)

    if clip:
        cs, cw, cn, ce = clip
        south = max(south, cs)
        west = max(west, cw)
        north = min(north, cn)
        east = min(east, ce)

    # Use finest pixel size among tiles (typically uniform 5m mesh)
    pixel_lat = min(t.pixel_lat for t in tiles)
    pixel_lon = min(t.pixel_lon for t in tiles)

    nrow = max(1, int(np.ceil((north - south) / pixel_lat)))
    ncol = max(1, int(np.ceil((east - west) / pixel_lon)))

    out = np.full((nrow, ncol), NODATA, dtype=np.float32)

    for tile in tiles:
        for r in range(tile.nrow):
            lat = tile.north - (r + 0.5) * tile.pixel_lat
            if lat < south or lat > north:
                continue
            out_r = int((north - lat) / pixel_lat)
            if out_r < 0 or out_r >= nrow:
                continue
            for c in range(tile.ncol):
                lon = tile.west + (c + 0.5) * tile.pixel_lon
                if lon < west or lon > east:
                    continue
                out_c = int((lon - west) / pixel_lon)
                if out_c < 0 or out_c >= ncol:
                    continue
                v = float(tile.data[r, c])
                if out[out_r, out_c] == NODATA:
                    out[out_r, out_c] = v
                else:
                    # Edge overlap: average
                    out[out_r, out_c] = (out[out_r, out_c] + v) / 2.0

    meta = {
        "crs": "EPSG:4326",
        "bbox": {"south": south, "west": west, "north": north, "east": east},
        "size": {"width": ncol, "height": nrow},
        "pixel_size_deg": {"lat": pixel_lat, "lon": pixel_lon},
        "nodata": NODATA,
        "tile_count": len(tiles),
        "tile_meshes": sorted({t.mesh for t in tiles}),
    }
    return out, meta


def write_geotiff(path: Path, array: np.ndarray, meta: dict) -> None:
    tifffile.imwrite(path, array, photometric="minisblack")
    bb = meta["bbox"]
    west, north = bb["west"], bb["north"]
    pixel_lon, pixel_lat = meta["pixel_size_deg"]["lon"], meta["pixel_size_deg"]["lat"]
    # Sidecar is authoritative for PoC (tifffile has limited GeoTIFF georef)
    sidecar = path.with_suffix(".geo.json")
    sidecar.write_text(
        json.dumps(
            {
                **meta,
                "georeference_note": "Origin at (west, north) pixel center; row increases south; use geo.json with rasterio/GDAL if strict georef needed",
                "origin_top_left": {"lon": west, "lat": north},
                "pixel_size_deg": {"lon": pixel_lon, "lat": -pixel_lat},
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def sample_elevation(meta_path: Path, tif_path: Path, lat: float, lon: float) -> float | None:
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    south, west, north = meta["bbox"]["south"], meta["bbox"]["west"], meta["bbox"]["north"]
    plat, plon = meta["pixel_size_deg"]["lat"], meta["pixel_size_deg"]["lon"]
    arr = tifffile.imread(tif_path)
    r = int((north - lat) / plat)
    c = int((lon - west) / plon)
    if r < 0 or c < 0 or r >= arr.shape[0] or c >= arr.shape[1]:
        return None
    v = float(arr[r, c])
    return None if v == NODATA else v


def main() -> int:
    source_dir = ROOT / "data/source"
    zips = sorted(source_dir.glob("FG-GML-*-DEM5A-*.zip"))
    if not zips:
        print("No DEM5A zip in data/source/", file=sys.stderr)
        return 1

    extract_dir = ROOT / "data/derived/_dem5a_extract"
    xml_paths = iter_gml_from_zips(zips, extract_dir)
    tiles = [parse_dem_gml(p) for p in xml_paths]
    print(f"Parsed {len(tiles)} tiles from {len(zips)} zip(s)")

    merged, meta = merge_tiles(tiles, CLIP_BBOX)
    valid = merged[merged != NODATA]
    print(
        f"Merged {merged.shape[1]}x{merged.shape[0]} px; "
        f"elev {valid.min():.1f}..{valid.max():.1f} m (valid cells {valid.size})"
    )

    out_tif = ROOT / "data/derived/shiroyama-dem5a-merged.tif"
    out_meta = ROOT / "data/derived/shiroyama-dem5a-merged.meta.json"
    write_geotiff(out_tif, merged, meta)
    out_meta.write_text(
        json.dumps(
            {
                "source_zips": [str(z.relative_to(ROOT)).replace("\\", "/") for z in zips],
                "output_tif": str(out_tif.relative_to(ROOT)).replace("\\", "/"),
                "sidecar_geo": str(out_tif.with_suffix(".geo.json").relative_to(ROOT)).replace("\\", "/"),
                **meta,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Wrote {out_tif}")
    print(f"Wrote {out_meta}")

    web_heights = ROOT / "web/terrain-spike/heights.bin"
    web_heights.parent.mkdir(parents=True, exist_ok=True)
    merged.astype("<f4").tofile(web_heights)
    print(f"Wrote {web_heights} (browser terrain-spike)")

    for label, lat, lon in [
        ("castle_ref", 34.167722, 132.156194),
        ("route02_end", 34.165939, 132.166356),
    ]:
        e = sample_elevation(out_meta, out_tif, lat, lon)
        print(f"sample {label}: {e} m")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
