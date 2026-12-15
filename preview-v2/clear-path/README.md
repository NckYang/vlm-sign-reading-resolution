# 導盲磚占用與淨空試跑

四個 GuideCaneOD 開發街景各保留兩個版本。第一張在導盲磚中央合成一顆實拍路錐，第二張使用同一張淨空背景。被移除的是實驗加入的路錐，街景原有的路旁物件仍在。最初的 d01 背景有固定柱靠近導盲磚，換成 d05 後才出表。舊版路錐在旁邊的試跑保留。

解析度條件為基準輸入、寬高各縮為 1/2、寬高各縮為 1/4。縮小以 Lanczos 取樣，再用 Bicubic 放回基準尺寸。問句固定為 `prompt.txt` 的同一條單圖問題。以 `manifest.csv` 的四對為準。

Qwen 和 Gemma 在三種解析度下都一律回答 NO。每個模型、每個解析度都是 4/8 張答對、0/4 對答對、0/4 次誤報與 4/4 次漏報。原圖沒有辨認出正例，這批結果無法有力地量化降低解析度造成的變化。

最終結果在 [Qwen](qwen-reviewed/summary.md) 和 [Gemma](gemma-reviewed/summary.md)。同目錄的 `predictions.csv` 及 `raw/` 保存單張結果。名稱不含 `-reviewed` 的目錄是換掉 d01 前的原始執行紀錄。

```powershell
python preview-v2/build_clear_path.py
$trial = @{ Manifest = 'preview-v2/clear-path/manifest.csv'; Conditions = 'full,half,quarter'; PromptFile = 'preview-v2/clear-path/prompt.txt' }
& .\pilot\run.ps1 @trial -Output preview-v2/clear-path/qwen-rerun
& .\pilot\run.ps1 @trial -Output preview-v2/clear-path/gemma-rerun -Model .hw3-runtime/range-gemma-q4.gguf -Mmproj .hw3-runtime/gemma-mmproj.gguf -ModelName Gemma-3-4B-IT-Q4_K_M
```
