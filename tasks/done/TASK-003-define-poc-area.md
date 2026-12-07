# TASK-003 PoC対象範囲の仮決定

## Goal
最初の3D試作に含める地理範囲を小さく固定する。

## Done
- [x] bboxまたはpolygonで対象範囲を定義
- [x] 始点・終点・候補下車地点を仮置き
- [x] 範囲を `docs/stock/` に反映

## Result
- 仕様: `docs/stock/poc-area.md`
- データ: `data/derived/poc-area-bbox.geojson`, `poc-area-scene-points.geojson`
- 主ルート: `route-candidate-01-summit-wide-road.geojson`（始終点を scene points に同期）