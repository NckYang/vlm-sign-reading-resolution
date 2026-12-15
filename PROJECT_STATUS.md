# HW3 project status

## Research question

Can Qwen2.5-VL distinguish a traffic cone on tactile paving from the same cone beside it? Does showing the target bounding box change performance on these matched images?

## Pilot

- Read the HW3 instructions and selected the GuideCaneOD v1.0 validation set as the image source.
- Selected five street photographs and generated ten controlled pairs, each with full-image and target-box variants. Image provenance, positions, and labels are in `pilot/placements.json` and `pilot/manifest.csv`.
- Implemented batch inference, resumable per-image response capture, and separate scoring. Setup and rerun commands are in `pilot/README.md`.
- Completed 40 local Qwen responses on the RTX 3050 with llama.cpp b13331 and the Vulkan backend. Each response JSON includes the prompt, input image hash, raw model response, and elapsed time. The first request took 25.62 s. The median was 0.716 s for the full-image condition and 0.709 s for the boxed condition.
- The full-image condition scored 11/20 images and 1/10 pairs, with 2/10 false alarms and 7/10 misses. The boxed condition scored 12/20 images and 2/10 pairs, with 0/10 false alarms and 8/10 misses. All 40 answers met the response format. See `pilot/results/summary.md`.
- The two boxed pairs answered correctly both came from the same background. The model missed many obstructions under both conditions. The ten pairs share five backgrounds and one drawn cone, so the pilot is too small to infer a general benefit of boxing.
- Regenerated the images with Pillow 12.0.0 and checked their hashes against the saved responses. Regenerated the Markdown and CSV summary tables byte-for-byte from the original responses. A second full inference run reproduced all 40 answers and the summary counts. Inference timings varied between runs. See `pilot/results/verification.json`.

## Next step

Completed the 1,024 image-token minimum comparison on the same 10 pairs. The original responses remain in `pilot/results`, and the new ones are in `pilot/results-min1024`. Only three answers changed. Full-image pair accuracy moved from 1/10 to 2/10, and boxed pair accuracy from 2/10 to 1/10. Median time increased from about 0.71 s to 1.13 s. See `pilot/token-comparison.md` for the table and image-level cases.

Use the default image-token setting for formal evaluation based on this pilot. Keep both image conditions and define how the ground-truth protocol handles edge contact before labeling formal examples. Keep the pilot backgrounds out of formal testing.

## Revised research focus

The primary variable is input image resolution. The three approved photo-composite pairs were tested at original resolution, one-half width and height, and one-quarter width and height. Downsampled images were restored to the same input dimensions before inference. The original-resolution box condition is supplemental. See `preview-v2/quality-pilot/results/summary.md`.

All four settings scored 3/6 per image and 0/3 per pair. The clean-image result leaves no room to measure a decline on the current pair metric in this pilot. Freeze the resolution intervention and data separation. Verify the clean-image baseline on a broader development set before freezing the model, question, and metric for formal testing.

Four new development scenes confirmed the floor for the Qwen occupancy task. The original, color-neutral, and ground-contact prompts each gave eight NO answers for eight full-resolution images, yielding 0/4 correct pairs. In a separate presence check on the same scenes, Qwen recognized the cone in all four positive images and correctly rejected all four no-cone backgrounds. See `preview-v2/development/README.md`. Keep this as an exploratory result and verify a different model on clean images before finalizing the occupancy test for the resolution study.

Gemma 3 4B IT also scored 0/4 pairs on the four development scenes and 0/3 on the approved preview scenes, with all YES answers. Removing the color word did not change its answers on the development scenes. The original images and original prompt were identical across models. See `preview-v2/gemma-comparison.md`. Preserve the resolution question and choose a visual task with a measurable clean-image baseline before starting the formal comparison.

Replaced the beside-path control with the original clear path. Ran both models on four reviewed occupied/clear pairs at baseline, half, and quarter linear resolution. Both models answered NO on all 48 scored inputs. The paired metric is at its floor even at baseline resolution. See `preview-v2/clear-path/README.md` for the reviewed manifest and output directories.

Input audit matched all 48 raw responses to the intended images and labels. Prompt-only diagnostics recovered a usable baseline: naming the cone moved Gemma from 0/4 to 2/4 correct pairs, and the more explicit foreground/base prompt reached 3/4. The latter Gemma prompt returned the same per-image predictions at all three resolutions on these four development pairs. It is a candidate for freezing before a fresh-scene test. See `preview-v2/clear-path/DIAGNOSTICS.md`.

## Formal results

Frozen Gemma settings were evaluated on 30 previously unused GuideCaneOD backgrounds, 60 paired images, and 180 responses. Baseline, half, and quarter resolution scored 28/30, 30/30, and 29/30 pairs. Relative to baseline, paired changes were +6.7 pp and +3.3 pp, with paired bootstrap intervals of [0.0, 16.7] and [−6.7, 13.3] pp. Raw response and image hashes were verified, and all four summary tables were rebuilt byte-for-byte. See `formal/FINDINGS.md` and `formal/README.md`.
