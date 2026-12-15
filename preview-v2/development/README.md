# 原圖辨識診斷

四個背景從 GuideCaneOD v1.0 驗證集抽取，排除了先前試跑的背景檔與目視判斷的近似重複畫面。同一對各有一張路錐在導盲磚中央，以及一張路錐位於旁邊。使用與新版預覽相同的 KMJ 路錐照片，個別依底座附近的導盲磚寬度縮放。這四對屬於開發資料。

| 單圖問法 | 已確認三對 | 四個新街景 | 新街景占用漏報 |
|---|---:|---:|---:|
| 原問法，描述為橘色路錐 | 0/3 對 | 0/4 對 | 4/4 |
| 刪掉顏色詞 | 1/3 對 | 0/4 對 | 4/4 |
| 提醒看底座正下方 | 0/3 對 | 0/4 對 | 4/4 |

四個新街景的八張原圖，在三種問法下均得到 NO。三種問法的解析度、輸入影像和其餘模型設定一致。移除「橘色」改善了先前三對中的一對，改善未出現在四個新街景。這組比較無法把失敗歸因到單一原因。

路錐存在性對照使用同樣四張街景，每個場景比對路錐在路徑中央的原圖與無路錐背景。只問「有沒有看見紅白路錐」時，Qwen 答對 8/8。四張有路錐的輸入與占用測試中的四張正例完全相同。這顯示模型能辨認這批圖中的路錐，但仍無法判定路錐底座和導盲磚的關係。這項對照沒有單獨評量模型是否找對導盲磚。

## 重跑

從工作區執行。指定另一個輸出目錄可保留目前的原始回答。

```powershell
python preview-v2/build_development.py
& .\pilot\run.ps1 -Output preview-v2/development/rerun-original -Manifest preview-v2/development/manifest.csv -Conditions full
& .\pilot\run.ps1 -Output preview-v2/development/rerun-color-neutral -Manifest preview-v2/development/manifest.csv -Conditions full -PromptFile preview-v2/quality-pilot/prompt-color-neutral.txt
& .\pilot\run.ps1 -Output preview-v2/development/rerun-ground-contact -Manifest preview-v2/development/manifest.csv -Conditions full -PromptFile preview-v2/quality-pilot/prompt-ground-contact.txt
& .\pilot\run.ps1 -Output preview-v2/development/rerun-presence -Manifest preview-v2/development/cone-presence.csv -Conditions full -PromptFile preview-v2/quality-pilot/prompt-cone-presence.txt
```
