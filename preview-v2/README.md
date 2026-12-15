# 新版配對預覽

左圖把路錐放在導盲磚中央，右圖把同一個路錐移到旁邊並留出空隙。每對固定背景、前景照片、縮放倍率、明暗調整和底座落點的畫面高度。底座附近的導盲磚寬度和相鄰路面是比例參考。畫面高度是控制同一遠近的近似，沒有相機或實際尺寸校正。

| 預覽 | GuideCaneOD 背景 | 比例參考 |
|---|---|---|
| 01 | `scene01` | 導盲磚寬度、相鄰地磚 |
| 02 | `scene03` | 導盲磚寬度、右側防撞柱 |
| 03 | `scene05` | 黃色導盲磚寬度、路邊短柱 |

背景來自 [GuideCaneOD v1.0](https://github.com/yolo0731/GuideCaneOD/releases/tag/v1.0) 的驗證集。完整原始檔名及雜湊記在 [舊試跑背景對照](../pilot/placements.json)。前景照片為 KMJ 的 [Pylon 01 KMJ.jpg](https://commons.wikimedia.org/wiki/File:Pylon_01_KMJ.jpg)，照片採 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。預覽對前景去背、調整比例與色調，並加入接地陰影。這批預覽供專案內確認，若要分發混合素材，請先核對兩套來源授權。

在工作區執行 `python preview-v2/build_previews.py` 可重生六張單圖和並排預覽。這次沒有執行模型。

## 後續畫質試跑

使用確認後的這三對測試原圖、寬高縮至 1/2、寬高縮至 1/4。兩種降解析度版本都放回原尺寸後才送入模型。原圖加框只作補充對照。

```powershell
python preview-v2/build_quality_pilot.py
& .\pilot\run.ps1 -Output preview-v2/quality-pilot/rerun -Manifest preview-v2/quality-pilot/manifest.csv -Conditions 'full,half,quarter,boxed'
python pilot/evaluate.py --score-only --output preview-v2/quality-pilot/results --manifest preview-v2/quality-pilot/manifest.csv --conditions full,half,quarter,boxed
```
