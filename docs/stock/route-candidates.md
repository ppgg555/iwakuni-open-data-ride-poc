# Route Candidates (TASK-001)

城山PoC用ルート候補。形状は OpenStreetMap から取得した折れ線（WGS84）を `data/derived/route-candidate-*.geojson` に保存している。

## 出典・ライセンス

| 項目 | 内容 |
|---|---|
| データ | OpenStreetMap |
| 取得 | Overpass API |
| ライセンス | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/) |
| 表記 | © OpenStreetMap contributors |
| 取得日 | 2026-09-18 |
| 再取得 | `python scripts/fetch_osm_highways.py` → `python scripts/export_osm_ways_geojson.py` |
| メタデータ | `data/source/osm-shiroyama-highways.meta.json` |

## PoC 対象範囲

`docs/stock/poc-area.md` および `data/derived/poc-area-bbox.geojson` を正とする（南西 34.158, 132.145 — 北東 34.175, 132.168）。紅葉谷公園側の舗装登山道全体を1本のタグ付き way としては、この bbox 内では特定できていない。

## 候補1: 山頂広路（PoC主候補）

| 項目 | 内容 |
|---|---|
| ファイル | `data/derived/route-candidate-01-summit-wide-road.geojson` |
| OSM way | [119009821](https://www.openstreetmap.org/way/119009821) |
| highway | `unclassified` |
| 全長（概算） | 約 1.08 km |
| 標高差（緯度差近似） | 約 +380 m（端点間。DEM未適用） |
| 想定体験 | ロープウェイ山頂駅付近から岩国城・天守方面へ進む、観光向けの**舗装された広い道**に相当する区間 |
| 始点（WGS84） | 34.168097, 132.158516 |
| 終点（WGS84） | 34.171518, 132.155369 |

現地では徒歩向けの管理された道路。PoCでは人力車視点の**乗車デモ**に最も向く候補とする（実車走行可否は本タスクの Out of Scope）。

## 候補2: 城山東側登坂（形状参考）

| 項目 | 内容 |
|---|---|
| ファイル | `data/derived/route-candidate-02-east-slope-climb-path.geojson` |
| OSM way | [118926215](https://www.openstreetmap.org/way/118926215) |
| highway | `path` |
| 全長（概算） | 約 1.01 km |
| 標高差（緯度差近似） | 約 +870 m（端点間。DEM未適用） |
| 想定体験 | 山腹を**登る**動きの参考。現地は山道・徒歩向け |
| 始点（WGS84） | 34.158130, 132.167426 |
| 終点（WGS84） | 34.165939, 132.166356 |

人力車PoCの主ルートとしては候補1を優先し、候補2は「登城の勾配感」を補う副候補または将来のルート合成用とする。

## OSM上の注意

- 山陽自動車道の「城山トンネル」区間（例: way 304752437）は登山ルートではない。
- 名称タグ付きの「城山登山道」単位の way は、今回の extract では見つかっていない（無名の `unclassified` / `path` が主体）。
- 2026年時点、紅葉谷公園から岩国城への登山道は市の告知どおり通行止めの可能性がある。PoCは仮想体験であり、現地通行状況の判断は Out of Scope。

## 次ステップ

- TASK-005: 候補1を Three.js 等でルート追従のスパイクに使用（始終点は `poc-area-scene-points.geojson`）
- 勾配表現: `poc-area.md` の DEM 事実を踏まえ、必要なら候補2 区間の合成を検討（TASK-005 / flow）
