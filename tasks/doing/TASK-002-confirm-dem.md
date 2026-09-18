# TASK-002 城山周辺DEMの取得可能範囲確認

## Goal
対象範囲で利用できる国土地理院DEMの解像度と取得方法を確定する。

## Progress（2026-09-18）
- [x] 解像度・取得方針の調査 → `docs/stock/dem-sources.md`
- [x] 2次メッシュ 513211 / 513221 を特定
- [ ] 基盤地図から DEM5A zip を `data/source/` に保存
- [ ] `data/source/gsi-dem5a-shiroyama.meta.json` の `retrieved_date` を更新

## Done
- 利用可能な最高解像度を確認
- 対象範囲を取得できる
- 出典・利用条件を記録
- PoC用変換方法の方針が決まる
