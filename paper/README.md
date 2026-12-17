# HW3 mini-thesis 初稿

本稿採 HW3 指定的單欄 arXiv preprint 樣式，依課堂投影片第 28–29 頁拆成下列檔案。作者欄沿用 HW1 檔名中的姓名與學號。

| 檔案 | 內容 |
|---|---|
| `main.tex` | 模板、字型、作者資料、章節順序及參考文獻入口 |
| `contents/abs.tex`、`contents/intro.tex` | 摘要、關鍵詞與緒論 |
| `contents/related.tex`、`contents/method.tex` | 相關研究與實驗設計 |
| `contents/exp.tex` | 成對錯誤表、正確率表、案例圖與結果說明 |
| `contents/disc.tex` | 討論、限制、結論、重現性與 AI 使用聲明 |
| `figs/case-preview.jpg` | f14、f16 案例圖，源自 `sign-formal/case-preview.jpg` |
| `ref.bib` | BibTeX 文獻及圖片來源 |
| `ai-log.md` | 逐次記錄 AI 協助的工作與查核方式 |

## 編譯

在本目錄使用 XeLaTeX，優先使用 Microsoft JhengHei。其他環境可安裝 Noto Serif CJK TC 與 Noto Sans CJK TC。

```powershell
xelatex -halt-on-error main.tex
bibtex main
xelatex -halt-on-error main.tex
xelatex -halt-on-error main.tex
```

也可執行 `tectonic main.tex`。匯入 Overleaf 時保留 `contents/` 和 `figs/` 路徑，以 `main.tex` 為主檔並選 XeLaTeX。產生的 `main.pdf` 可與原始檔一同提交，Git 設定會忽略本機編譯副產物。

實驗資料、原始回答、重評分與分析指令見 [正式實驗 README](../sign-formal/README.md)。

LaTeX 樣式來源見 [作業指定的 Overleaf 模板](https://www.overleaf.com/latex/templates/style-and-template-for-preprints-arxiv-bio-arxiv/fxsnsrzpnvwc) 與 [arxiv-style 原始碼](https://github.com/kourgeorge/arxiv-style)。

全文修訂版見 [vlm-sign-reading-resolution.pdf](vlm-sign-reading-resolution.pdf)。

