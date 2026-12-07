# PoC Area（TASK-003）

最初のブラウザ3D試作に含める地理範囲と、乗車・下車の基準点。  
DEM クリップ・地形スパイク・ルート GeoJSON はこの範囲を前提とする。

## 対象 bbox（WGS84）

| 辺 | 度 |
|---|---|
| 南 | 34.158 |
| 西 | 132.145 |
| 北 | 34.175 |
| 東 | 132.168 |

- ポリゴン: `data/derived/poc-area-bbox.geojson`
- DEM 統合クリップ（`scripts/dem_gml_to_geotiff.py` の `CLIP_BBOX`）と同一

### 含めるもの

- 岩国城・城山山腹および山頂側の観光導線（OSM / DEM で表現できる部分）
- ロープウェイ山頂駅付近〜岩国城方面の PoC 主ルート候補（候補1）
- 東側登坂 path（候補2）は**範囲内の副データ**（勾配・標高の参考）

### 含めないもの（初期 PoC）

- 錦帯橋・市中心部・岩国駅周辺（範囲外。将来の延長候補）
- 城山全域の完全再現

## 乗車ルート（v1）

| 項目 | 内容 |
|---|---|
| 採用 GeoJSON | `data/derived/route-candidate-01-summit-wide-road.geojson` |
| OSM way | 119009821 |
| 想定 | 山頂側広路から岩国城方面へ進む**仮想人力車ライド**（実走可否は対象外） |

詳細は `docs/stock/route-candidates.md`。

### 始点・終点（WGS84）

| 役割 | 緯度 | 経度 | DEM5A 標高（おおよそ） |
|---|---:|---:|---:|
| 乗車始点 `ride_start` | 34.168097 | 132.158516 | 13 m |
| 乗車終点 `ride_end` | 34.171518 | 132.155369 | 17 m |

地点 Feature: `data/derived/poc-area-scene-points.geojson`  
標高は `shiroyama-dem5a-merged` 上のセル中心サンプル（2026-09-18 再現ビルド）。

## 下車候補（仮・最大3箇所）

| ID | ラベル | 緯度 | 経度 | DEM5A 標高（おおよそ） | 備考 |
|---|---|---:|---:|---:|---|
| `dismount_01_summit` | 山頂駅付近 | 34.168097 | 132.158516 | 13 m | 乗車始点と同一（初期デモの停車・下車テスト用） |
| `dismount_02_castle` | 岩国城付近 | 34.167722 | 132.156194 | 11 m | ガイド・眺望の代表点（城参考座標） |
| `dismount_03_midroute` | 主ルート中間 | 34.169498 | 132.160803 | 16 m | 乗車中の途中下車テスト用 |

TASK-006 で停止・カメラ挙動を実装するまでの**仮置き**。現地名称・公式施設境界との突合は行っていない。

## 地形・ルートに関する確定事実

- 候補1 の折れ線上では、DEM5A サンプル標高がおおよそ **10〜17 m** にとどまる。
- 候補2 終点付近では同 DEM 上 **約 243 m** まで上がる。
- よって **「登城の勾配感」を出す主ルートは、現状の候補1だけでは不足しうる**。TASK-005 以降でルート合成・候補見直しが必要になりうるが、PoC v1 の範囲・始終点は上表で固定する。

## 再現

```text
python scripts/fetch_osm_highways.py
python scripts/export_osm_ways_geojson.py
pip install -r requirements-scripts.txt
python scripts/dem_gml_to_geotiff.py
```

地形確認: `web/terrain-spike/README.md`