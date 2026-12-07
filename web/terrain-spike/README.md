# 地形スパイク（TASK-004 着手）

## 前提

- `python scripts/dem_gml_to_geotiff.py` で DEM 生成済みであること
- ブラウザ用 `web/terrain-spike/heights.bin`（スクリプト実行時に自動生成。無い場合は TIF から `python scripts/dem_gml_to_geotiff.py` を再実行）

## 起動

リポジトリ直下で:

```powershell
python -m http.server 8765
```

ブラウザ: http://127.0.0.1:8765/web/terrain-spike/