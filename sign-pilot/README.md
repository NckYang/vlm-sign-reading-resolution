# 指標解析度開發試跑

十張實拍指標來自機場、車站、醫院及街頭照片。來源頁與原始下載連結、取景範圍、人工設施名稱和方向答案都在 [annotations.csv](annotations.csv)。本地裁切保留目標標牌，每張選一列向左及一列向右。部分圖中也保留其他可見列。這批有不同來源的照片，供本機開發試跑。若要把圖併入公開資料集，需個別確認授權。

每支箭頭有兩條彼此獨立的問句。一條提供列位置，另一條提供設施名稱。每一題各跑裁切後的基準圖、寬高縮至 1/2 和 1/4 並放回基準尺寸的版本。每條推論只傳入一張圖和一個問題，先跑完整基準組才進入其他解析度。

每種解析度有 20 個列方向回答和 20 個設施方向回答。只有明確 LEFT 或 RIGHT 會被接受。每張的錯誤詳見 `results/predictions.csv`。相同箭頭在同一解析度下，列方向答對、設施方向答錯的對照收在 `results/cases.csv`。

Gemma 對原圖、半解析度、四分之一解析度的指定列分數為 18/20、16/20、15/20，指定設施則為 18/20、17/20、16/20。兩種問法都下降。這批開發圖沒有顯示指定設施下降更多。同一張圖的兩支箭頭並非獨立樣本。

兩個列方向正確但設施方向錯誤的案例都出自 s07。基準圖的 Gates 1–4 應向左，指定設施卻答向右。四分之一解析度的 Gates 5–12 應向右，指定設施從基準圖答對，變為答向左。正式集可收斂成兩列都完整清楚、上下方箭頭方向平衡，並限制傾斜程度。若要解釋是哪個環節出錯，可另外請模型讀出箭頭所在列的文字。

```powershell
python sign-pilot/build.py
& .\pilot\run.ps1 -Output sign-pilot/rerun -Manifest sign-pilot/manifest.csv -Conditions 'full,half,quarter' -Directional -Model .hw3-runtime/range-gemma-q4.gguf -Mmproj .hw3-runtime/gemma-mmproj.gguf -ModelName Gemma-3-4B-IT-Q4_K_M
python pilot/evaluate.py --score-only --output sign-pilot/results --manifest sign-pilot/manifest.csv --conditions full,half,quarter --directional
```

## 清楚版面子集重跑

從原開發集選 s01、s03、s04、s05、s06、s09，裁切畫面內各有兩列且兩個箭頭可見。以 `clear-subset.csv` 重跑 72 筆並存到 `clear-results/`。原圖指定列與指定設施均為 12/12，半解析度及四分之一解析度均分別為 10/12 和 11/12。三種解析度都沒有出現同一箭頭的指定列答對、指定設施答錯。這是同一開發集的重跑。
