# Gemma 3 4B IT 原圖試跑

Gemma 與 Qwen 使用相同的原圖、答案標籤、單圖問題及計分方式。問題沿用先前 Qwen 基準的文字。這次比較包含四對開發街景與先前確認的三對新版預覽，兩批分開報告。每個模型沿用自身的預設影像處理方式。這批影像屬開發資料。

## 結果

| 資料 | 模型及問法 | 單張答對 | 整對答對 | 旁邊誤報 | 壓到漏報 |
|---|---|---:|---:|---:|---:|
| 四對新街景 | Qwen，原問法 | 4/8 | 0/4 | 0/4 | 4/4 |
| 四對新街景 | Gemma，原問法 | 4/8 | 0/4 | 4/4 | 0/4 |
| 四對新街景 | Gemma，移除顏色字眼 | 4/8 | 0/4 | 4/4 | 0/4 |
| 三對新版預覽 | Qwen，原問法 | 3/6 | 0/3 | 1/3 | 2/3 |
| 三對新版預覽 | Gemma，原問法 | 3/6 | 0/3 | 3/3 | 0/3 |

逐筆核對兩模型原問法的 14 張圖片 SHA-256 和提示詞。Gemma 對兩批原圖一律答 YES。加跑移除顏色詞的四對新街景時，答案也一律為 YES。四對新街景中 Qwen 則一律答 NO。兩個模型的原圖結果都未提供足夠的成對正確率，供目前的降解析度實驗觀察是否下降。

原始回答與推論時間見 [四對新街景](gemma-originals/development/predictions.csv)、[三對新版預覽](gemma-originals/preview/predictions.csv) 和 [移除顏色詞](gemma-originals/development-color-neutral/predictions.csv)。

## 模型版本與重跑

使用 [ggml-org 的 Gemma 3 4B IT 固定版本](https://huggingface.co/ggml-org/gemma-3-4b-it-GGUF/tree/d097622)，以 llama.cpp b13331 和 Windows Vulkan 執行。

| 模型檔 | 本機路徑 | SHA-256 |
|---|---|---|
| `gemma-3-4b-it-Q4_K_M.gguf` | `.hw3-runtime/range-gemma-q4.gguf` | `882e8d2db44dc554fb0ea5077cb7e4bc49e7342a1f0da57901c0802ea21a0863` |
| `mmproj-model-f16.gguf` | `.hw3-runtime/gemma-mmproj.gguf` | `8c0fb064b019a6972856aaae2c7e4792858af3ca4561be2dbf649123ba6c40cb` |

```powershell
& .\preview-v2\run_gemma.ps1 -OutputRoot preview-v2/gemma-rerun
```
