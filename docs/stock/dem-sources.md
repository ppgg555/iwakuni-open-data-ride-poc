# DEM Sources (TASK-002)

城山PoC暫定 bbox（`docs/stock/route-candidates.md` と同じ）で利用できる国土地理院の数値標高モデル（DEM）の調査結果。

## 結論（PoC向け）

| 項目 | 方針 |
|---|---|
| **採用解像度** | **5m メッシュ DEM5A（航空レーザ測量）** を第一選択 |
| **1m DEM（DEM1A）** | 中国地方の航空レーザ整備（例: 調査計画 R03GC0004/0005）は進んでいるが、本 bbox を `getelevation` で試した限り **参照ソースはすべて 5m レーザ**。**1m を前提にしない** |
| **10m DEM** | bbox 端などで **フォールバック** される可能性あり（API 上 `hsrc: 10m` を1点確認） |
| **取得** | [基盤地図情報ダウンロード](https://service.gsi.go.jp/kiban/app/map/)（要ユーザー登録・ログイン） |
| **PoC変換** | GML（DEM5A）→ GeoTIFF 等 → ブラウザ用 heightmap / メッシュ（詳細は下記） |

## 対象範囲のカバー確認（2026-09-18）

スクリプト `scripts/probe_dem_coverage.py` で bbox 内 5×5 点を `[標高 API](https://cyberjapandata2.gsi.go.jp/general/dem/scripts/getelevation.php)` に問い合わせ。

| 結果 | 値 |
|---|---|
| 標高（サンプル） | 約 **7.6 m 〜 251.6 m** |
| 主な `hsrc` | **5m（レーザー）**（24/25 点） |
| 例外 | **10m**（1/25 点） |

ルート関連の代表点:

| 地点 | 概略標高 (API) | hsrc |
|---|---|---|
| 岩国城付近（参考座標 34.167722, 132.156194） | 11 m | 5m（レーザー） |
| ルート候補1 始点 | 13.1 m | 5m（レーザー） |
| ルート候補2 終点 | 241.9 m | 5m（レーザー） |

**注意:** 候補1 の OSM 折れ線と、城・山頂付近の想定標高（約 200 m 級）に **ギャップ** がある。DEM 適用前に TASK-003 でルート端点・形状を見直す（OSM way の位置ずれの可能性）。

## ダウンロード単位（2次メッシュ）

`scripts/dem_meshes_for_bbox.py` より、暫定 bbox をおおう **2次メッシュ（DEM5A の zip 単位）**:

- **513211**
- **513221**

基盤地図情報ダウンロードで「数値標高モデル」→「5mメッシュ 5A（航空レーザ測量）」を選び、上記メッシュを取得する。

3次メッシュ（GML 1 ファイル ≈ 約 1 km 四方）の例:

- 51321183, 51321193（候補2 付近）
- 51322102（候補1・城参考点付近）

## データ形式・ファイル

| 項目 | 内容 |
|---|---|
| 形式 | 基盤地図情報 GML（数値標高モデル） |
| 5m 解像度 | 1 点 5 m（第 3 次メッシュ内の標高格子） |
| 座標系 | 世界測地系（測地系 2011 / 2024 移行後の更新あり。取得時の作成年月を記録） |
| 原典ファイル名例 | `FG-GML-513221-DEM5A.zip` 内の `FG-GML-5132-21-rr-DEM5A-yyyymmdd.xml` |

大容量 zip は **Git に含めない**。取得日・メッシュ番号を `data/source/*.meta.json` に記録する。

## 出典・利用条件

| 項目 | 内容 |
|---|---|
| 提供元 | 国土地理院（基盤地図情報・数値標高モデル） |
| ポータル | https://www.gsi.go.jp/kiban/ |
| 利用 | [基盤地図情報利用約款](https://www.gsi.go.jp/kiban/terms.html) に従う |
| 表示 | 出典「国土地理院」および https://www.gsi.go.jp/ の明示（約款に準拠） |
| 二次利用 | 約款・提供データの条件範囲内（改変時の取り扱いに注意） |

## PoC 用変換（実施済み 2026-09-18）

| 成果物 | パス |
|---|---|
| 統合 DEM（Float32） | `data/derived/shiroyama-dem5a-merged.tif`（Git 対象外・ローカル生成） |
| 地理参照メタ | `data/derived/shiroyama-dem5a-merged.meta.json`, `.geo.json` |
| 再現 | `pip install -r requirements-scripts.txt` → `python scripts/dem_gml_to_geotiff.py` |

- 入力: `data/source/FG-GML-513211-DEM5A-20250620.zip`, `FG-GML-513221-DEM5A-20250620.zip`
- 183 タイル（3 次メッシュ XML）を PoC bbox でクリップ・モザイク
- クリップ後おおよそ **415×307 px**、標高 **約 4.3〜300 m**（有効セル）
- 厳密 GeoTIFF タグは未付与。**`.geo.json` を georef の正**とする（TASK-004 で GDAL 化してもよい）

## PoC 用変換方針（TASK-004 以降）

1. **正式経路（推奨）**  
   - 上記 `shiroyama-dem5a-merged.tif` を heightmap として Three.js 地形に載せる  
   - 必要なら GDAL で GeoTIFF タグ付きに再出力  

2. **スパイク用の軽量経路**  
   - ルート頂点ごとに標高 API で Z を付与（量が少ないうちは可。**利用量・利用規約を確認**）  
   - 地形全体の見た目だけ急ぐ場合は [地理院タイル](https://maps.gsi.go.jp/development/tileCoordCheck.html)（**DEM 原典の代替ではない**。演出と現実地形の区別を README で維持）  

3. **ルートへの標高付与**  
   - GeoTIFF 完成後: ルート GeoJSON の各 `(lon, lat)` でバイリニアサンプル → `properties.elevation_m`  
   - 勾配: 連続点間の Δh / 水平距離  

再現用スクリプト:

- `scripts/dem_gml_to_geotiff.py` — zip → 統合 GeoTIFF  
- `scripts/probe_dem_coverage.py` — API で bbox の hsrc 集計  
- `scripts/latlon_to_mesh.py` — メッシュコード  
- `scripts/dem_meshes_for_bbox.py` — 要ダウンロード 2 次メッシュ一覧  

## 1m DEM の追跡（任意）

- 整備計画: [高精度標高データ](https://www.gsi.go.jp/gazochosa/gazochosa41019.html)（中国1/中国2 等）  
- **提供範囲の確定**は地理院地図の整備状況表示、または基盤地図ダウンロード UI で 1m メッシュ（DEM1A）を城山中心に確認する  
- PoC 初版は **5m で十分**（M0/M1 の「山の起伏」確認目的）

## 関連タスク

- TASK-003: bbox 確定 → 2 次メッシュ一覧の更新  
- TASK-004: 本ドキュメントの「正式経路」で地形スパイク  
- TASK-001 ルート: DEM サンプル結果を踏まえ端点再確認
