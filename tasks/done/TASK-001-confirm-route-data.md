# TASK-001 城山ルート候補の公開データ確認

## Goal
城山を登るPoCルート候補について、公開データ上で道路形状を取得できることを確認する。

## In Scope
- OSM等で対象道路・管理道を確認
- ルート候補を1〜2本に絞る
- 取得形式を確認

## Out of Scope
- 実車走行可否の判断
- 現地許可の確認

## Done
- [x] ルート候補が図示または座標列で保存できる
- [x] 出典とライセンスを記録している

## Result
- 確定仕様: `docs/stock/route-candidates.md`
- GeoJSON: `data/derived/route-candidate-01-summit-wide-road.geojson`, `route-candidate-02-east-slope-climb-path.geojson`
- 取得スクリプト: `scripts/fetch_osm_highways.py`, `scripts/export_osm_ways_geojson.py`
