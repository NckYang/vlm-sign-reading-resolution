# 影像解析度對視覺語言模型判讀指標方向的影響

HW3 mini-thesis。以 Gemma 3 4B IT 測試 20 張實拍指標的 40 支箭頭，比較「指定列位置」與「指定設施名稱」兩種提問。在四分之一解析度下，兩問各答對 33/40 與 34/40，但有 9/40 支箭頭得到相反的方向。

- [論文 PDF](paper/vlm-sign-reading-resolution.pdf)
- [LaTeX 原始檔及編譯方式](paper/README.md)
- [正式實驗規格](sign-formal/PROTOCOL.md)及[執行環境與 SHA-256](sign-formal/runtime.json)

## 從 240 筆原始回覆重現論文數據

在 repo 根目錄執行以下指令。使用 Python 3.13.5 與 Pillow 12.0.0，無需 GPU、模型權重或 API 憑證。

```text
python -m pip install -r pilot/requirements.txt
python sign-formal/reproduce.py
```

程式先核對 89 個凍結檔案的 SHA-256，接著從原始 JSON 重新評分、執行 10,000 次照片層級 bootstrap，並核對六份重新產生的 CSV。結果寫入新的 `reproduced/` 目錄。再次執行可用 `--output reproduced-next` 指定新目錄。

| 論文項目 | 重現輸出 |
|---|---|
| 樣本數、有效回覆數、上排方向平衡及旅館照片數 | `paper-results.md` |
| 表 1 的四種成對結果及不一致率 | `paired-errors.csv`、`paper-results.md` |
| 表 2 的正確率、相對基準的變化、兩問降幅差及 95% bootstrap 區間 | `resolution-effects.csv`、`paired-errors.csv` |
| 23 筆方向錯誤及各組左右方向的正確率 | `predictions.csv`、`paper-results.md` |
| 圖 2 兩個案例在三種解析度的正解與兩問輸出 | `predictions.csv`、`error-cases.csv`、`paper-results.md` |

摘要、結果與結論使用同一組輸出。論文中的像素尺寸範例是縮放設定的算例，模型、縮放與抽樣參數見[正式規格](sign-formal/PROTOCOL.md)、[建圖程式](sign-pilot/build.py)及[分析程式](sign-formal/analyze.py)。

## 資料與程式位置

- [正式標註與來源](sign-formal/annotations.csv)、[凍結輸入清單](sign-formal/input-lock.json)、[模型實際收到的 60 張影像](sign-formal/images)及[原始照片](sign-formal/sources)。
- [正式提問與正解](sign-formal/manifest.csv)以及[模型原始回覆](sign-formal/results/raw)。
- [評分入口](pilot/evaluate.py)、[方向題計分](sign-pilot/score_signs.py)、[統計分析](sign-formal/analyze.py)及[一鍵重現程式](sign-formal/reproduce.py)。
- [開發集](sign-pilot/README.md)及其來源照片，用於查驗正式測試的排除條件。
- [論文圖件](paper/figs)使用正式實驗影像。原始照片的出處見各自的標註清單，攝影作品權利歸原權利人。

## 重新做模型推論

[正式實驗 README](sign-formal/README.md)提供從來源照片重建影像與執行 llama.cpp 的 PowerShell 指令。重新推論需要獨立取得相容的 llama.cpp、Gemma 3 4B IT Q4_K_M 權重及視覺投影檔。原始執行環境的 SHA-256 記錄在 [runtime.json](sign-formal/runtime.json)，現有數字的重現以此 repo 保存的原始回覆為準。

