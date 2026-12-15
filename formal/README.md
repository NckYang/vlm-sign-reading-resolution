# 導盲路徑占用與影像解析度正式測試

正式測試從 GuideCaneOD v1.0 官方驗證切分的封存檔前 300 MiB 順序初篩。先用類別標註找出導盲磚影像，再目視挑出 30 個前景導盲磚清楚的背景，排除近似重複畫面及過去試跑影像。正式背景檔案的 SHA-256 均與先前開發影像不同。資料缺少可用的逐張地點資料，因此未另外驗證地理路段完全獨立。

每一對共用同一背景。占用圖合成一顆實拍路錐，淨空圖保留無路錐的背景。縮印之後還原至各自基準圖的像素尺寸。每組使用完全相同的問題和模型設定。正式設計見 [PROTOCOL.md](PROTOCOL.md)，執行前固定的檔案雜湊見 [input-lock.json](input-lock.json)。

## 檔案

- [背景來源與雜湊](sources.json)、[落點與尺寸](placements.csv)、[影像與答案清單](manifest.csv)。
- [正式計分](results/summary.md)、[成對解析度差異](results/resolution-effects.md)、[逐張預測](results/predictions.csv)、[逐對預測](results/pairs.csv)。完整回覆保存在 `results/raw/`。
- [第 1 批合成圖檢查](review-1.jpg)、[第 2 批合成圖檢查](review-2.jpg)。

## 重現

工作區使用 Pillow 12.0.0。模型套件與雜湊見 [Gemma 版本紀錄](../preview-v2/gemma-comparison.md)。背景來自 [GuideCaneOD v1.0](https://github.com/yolo0731/GuideCaneOD/releases/tag/v1.0)，前景照片由 KMJ 提供，見 [來源及授權](../preview-v2/README.md)。

```powershell
python formal/build.py
& .\formal\run.ps1
```

有已存回覆時，會驗證對應圖像及提示並重生結果。若要完整重跑並保留本次結果，指定另一個輸出目錄。

```powershell
& .\pilot\run.ps1 -Output formal/rerun -Manifest formal/manifest.csv -Conditions 'full,half,quarter' -PromptFile formal/prompt.txt -Model .hw3-runtime/range-gemma-q4.gguf -Mmproj .hw3-runtime/gemma-mmproj.gguf -ModelName Gemma-3-4B-IT-Q4_K_M
```
