# 指標方向正式實驗

本目錄存放 Gemma 3 4B IT 的指標方向主實驗。採用 20 張未用於開發的指標照片，每張的上排、下排都分別問指定列和指定設施，三種解析度合計 240 題。

- [正式規格](PROTOCOL.md) 說明預先固定的樣本條件、問法和評分。
- [樣本與人工標註](annotations.csv) 包含來源頁和原檔連結、人工答案、取景座標及逐張入選理由。來源照片保留在 `sources/`，基準圖可在 [20 張樣本預覽](review.jpg) 查閱。實際傳給模型的 60 張影像在 `images/`。
- [凍結清單](input-lock.json) 固定樣本、提示詞、影像和評分程式的 SHA-256。
- [研究結果](FINDINGS.md) 包含結果表、錯誤案例和限制。模型原始回覆、耗時和輸入雜湊在 `results/raw/`，逐題評分在 `results/predictions.csv`。

篩選時剔除方向在同一水平列、箭頭有斜向或只有單一方向、文字不可讀、樣品圖或可疑合成圖，以及開發集重複。例子包括開發集醫院橘色指標的同一張照片 c196、左右並排的 c033、其中一支斜向的 c001，以及商品示意圖 c169。本批以公開圖片做便利抽樣，飯店房號是最大類型。部分標牌是一區多行文字共用一支箭頭，按上下方向區塊標註。

## 重跑

在專案根目錄執行 PowerShell。使用現有 `.hw3-runtime/` 中的 llama.cpp 及 Gemma 量化權重。影像使用 Pillow 12.0.0 產生。Python、Pillow 版本及執行檔和權重雜湊見 [runtime.json](runtime.json)。重跑寫入獨立的輸出資料夾。

```powershell
python sign-pilot/build.py --root sign-formal
python sign-formal/lock_inputs.py --check
& .\pilot\run.ps1 -Output sign-formal/rerun -Manifest sign-formal/manifest.csv -Conditions 'full,half,quarter' -Directional -Model .hw3-runtime/range-gemma-q4.gguf -Mmproj .hw3-runtime/gemma-mmproj.gguf -ModelName Gemma-3-4B-IT-Q4_K_M
python sign-formal/analyze.py sign-formal/rerun
```

使用既有原始回覆重產論文數據，請依照[專案首頁](../README.md)執行 `python sign-formal/reproduce.py`。以下為直接重算正式結果目錄的指令。

```powershell
python sign-formal/lock_inputs.py --check
python pilot/evaluate.py --score-only --output sign-formal/results --manifest sign-formal/manifest.csv --conditions full,half,quarter --directional
python sign-formal/analyze.py sign-formal/results
```


## 標註修正紀錄

初次執行期間比對了 f13 的原尺寸影像，發現下排房號應為 202–206。隨即中止，將原凍結清單、舊標註、舊問句及 52 筆原始回覆保留在本機的 `aborted-first-run/` 工作紀錄。修正該房號、重新建置與凍結後，從零執行 240 題。正式報告只使用重新凍結後的完整結果。


### 取得推論環境

- 從 [llama.cpp b13331](https://github.com/ggml-org/llama.cpp/releases/tag/b13331) 取得 Windows x64 Vulkan 套件，解壓至 `.hw3-runtime/llama-api/`，使 `llama-server.exe` 和它的 DLL 位於同一目錄。原始回覆記錄的 build fingerprint 為 `b13331-9a576d607`。
- 下載 [Gemma Q4_K_M 權重](https://huggingface.co/ggml-org/gemma-3-4b-it-GGUF/blob/main/gemma-3-4b-it-Q4_K_M.gguf)，存成 `.hw3-runtime/range-gemma-q4.gguf`。
- 下載 [F16 視覺投影檔](https://huggingface.co/ggml-org/gemma-3-4b-it-GGUF/blob/main/mmproj-model-f16.gguf)，存成 `.hw3-runtime/gemma-mmproj.gguf`。

兩個 GGUF 下載頁的 SHA-256 與 [runtime.json](runtime.json) 相符。下載後可用 PowerShell 的 `Get-FileHash -Algorithm SHA256` 核對三個檔案，再執行前述重跑命令。硬體或執行環境不同時，重新生成的回答可能有差異。
