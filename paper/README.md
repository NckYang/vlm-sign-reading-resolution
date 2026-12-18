# 降低影像解析度後，VLM 判讀指標方向時會出現哪些錯誤？

| 檔案 | 內容 |
|---|---|
| `main.tex` | 模板、字型、作者資料、章節順序及參考文獻入口 |
| `contents/abs.tex`、`contents/intro.tex` | 摘要、關鍵詞與緒論 |
| `contents/related.tex`、`contents/method.tex` | 相關研究與實驗設計 |
| `contents/exp.tex` | 成對錯誤表、正確率表、案例圖與結果說明 |
| `contents/disc.tex` | 討論、限制、結論、重現性與 AI 使用聲明 |
| `figs/task-example.png`、`figs/case-preview.jpg` | 圖 1 使用 f16 的基準圖，圖 2 對照 f14 與 f16 在基準與半尺寸下的影像 |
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

## 核對本文數據

在專案根目錄執行 `python sign-formal/reproduce.py`。預設輸出目錄 `reproduced/` 須尚未存在。也可用 `--output` 指定新目錄，再把下列程式中的路徑改成該目錄。

`paper-results.md` 的 Table 1 和 Table 2 對應論文前兩張表，Figure 2 cases 對應表 3。`row` 表示問位置，`facility` 表示問目的地。以下 PowerShell 指令核對第 4.2 節與第 4.4 節的補充統計，將照片編號與上、下排合在一起辨認每支箭頭。

```powershell
$answers = Import-Csv -Encoding UTF8 reproduced/predictions.csv
$arrows = $answers | Group-Object sign_id, arrow
$baseline = $arrows | Where-Object {
    @($_.Group | Where-Object { $_.condition -eq 'full' -and $_.correct -eq '1' }).Count -eq 2
}
$baseline.Count
foreach ($level in 'half', 'quarter') {
    $level
    $baseline | ForEach-Object {
        $wrong = @($_.Group | Where-Object { $_.condition -eq $level -and $_.correct -eq '0' })
        if ($wrong.Count -eq 0) { 'both correct' }
        elseif ($wrong.Count -eq 2) { 'both wrong' }
        else { $wrong[0].task + ' wrong' }
    } | Group-Object | Select-Object Name, Count
}
($answers | Where-Object { $_.correct -eq '0' } | Group-Object sign_id, arrow).Count
```

基準圖有 37 支兩問都對。依「兩問都對、只有問位置錯、只有問目的地錯、兩問都錯」的順序，半尺寸為 33、1、2、1，四分之一尺寸為 28、4、4、1。最後一行數出三組合計至少答錯一次的 12 支箭頭。第 4.2 節只追蹤基準兩問都對的 37 支，表 1 包含全部 40 支。

