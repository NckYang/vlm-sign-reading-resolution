---
name: vlm-sign-reading-resolution
description: Reproduce and audit the published VLM sign-reading resolution results, inspect paired arrow answers, or rerun the pilot or formal inference when requested. Use for checking the mini-thesis tables and cases against the repository data.
---

# VLM sign-reading resolution

Run commands from the repository root. Use the dependencies in `pilot/requirements.txt`. Keep formal data (`f01`–`f20`) separate from pilot data (`s01`–`s10`) when reporting paper metrics.

## Reproduce the published results

1. Run `python sign-formal/reproduce.py`. If `reproduced/` already exists, pass `--output` with a new directory.
2. The script verifies the input lock, copies archived model outputs, rescores and analyzes those copies, then compares six CSVs against the archived results. Report any mismatch from the command and identify the affected file. For a lock failure, inspect the reported inputs and checkout before considering any change to the lock.
3. Use the generated `paper-results.md` to verify the paper's accuracy, paired disagreements, bootstrap intervals, left/right errors, and figure cases. For individual answers use the generated `predictions.csv`. Compare claims against `paper/contents/` and identify the resolution, prompt type, and denominator.

## Run new inference

For a request to run the model again, follow the relevant commands in `sign-formal/README.md` or `sign-pilot/README.md`. The formal README documents the original runtime and model checksums. Use a separate output directory for new predictions, keeping published raw outputs available for comparison.

Use `python sign-formal/lock_inputs.py --check` to verify existing formal inputs. Creating a new lock belongs to a deliberately new protocol. To analyze a new run, first score its predictions using the documented runner, then run `python sign-formal/analyze.py OUTPUT_DIR` on the directory containing the resulting `predictions.csv`.

For a paper audit, check the requested claims and report discrepancies. When the user requests LaTeX edits, follow the build instructions in `paper/README.md`.

