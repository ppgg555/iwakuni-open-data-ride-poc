# TASK-002 城山周辺DEMの取得可能範囲確認

## Goal
対象範囲で利用できる国土地理院DEMの解像度と取得方法を確定する。

## Done
- [x] 利用可能な最高解像度を確認
- [x] 対象範囲を取得できる
- [x] 出典・利用条件を記録
- [x] PoC用変換方法の方針が決まる

## Result
- 仕様: `docs/stock/dem-sources.md`
- 原典: `data/source/FG-GML-513211-DEM5A-20250620.zip`, `FG-GML-513221-DEM5A-20250620.zip`
- メタ: `data/source/gsi-dem5a-shiroyama.meta.json`
- 変換: `scripts/dem_gml_to_geotiff.py` → `data/derived/shiroyama-dem5a-merged.tif`
