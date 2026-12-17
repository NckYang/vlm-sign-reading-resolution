"""Regenerate the paper's quantitative results from the archived model responses."""
import argparse
import csv
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
FORMAL = PROJECT / "sign-formal"
ARCHIVE = FORMAL / "results"
LEVELS = ("full", "half", "quarter")


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def run(script, *args):
    subprocess.run([sys.executable, str(PROJECT / script), *map(str, args)], check=True)


def write_report(output):
    annotations = read_csv(FORMAL / "annotations.csv")
    development = read_csv(PROJECT / "sign-pilot/annotations.csv")
    predictions = read_csv(output / "predictions.csv")
    pairs = read_csv(output / "paired-errors.csv")
    effects = read_csv(output / "resolution-effects.csv")
    summary = read_csv(output / "summary.csv")
    top_directions = Counter(row["top_gold"] for row in annotations)
    scenes = Counter(row["scene"] for row in annotations)
    indexed = {(r["sign_id"], r["arrow"], r["condition"], r["task"]): r for r in predictions}
    lines = [
        "# Reproduced paper results",
        "",
        f"Formal photos: {len(annotations)}. Development photos excluded: {len(development)}.",
        f"Hotel photos: {scenes['hotel']}. Top arrows: {top_directions['LEFT']} left, "
        f"{top_directions['RIGHT']} right.",
        f"Labeled arrows: {sum(top_directions.values()) * 2}. Responses: {len(predictions)}. "
        f"Invalid responses: {sum(int(r['invalid']) for r in summary)}.",
        "",
        "## Table 1 and paired bootstrap",
        "",
        "| Condition | Both correct | Row only | Facility only | Both wrong | Disagreement | Change difference (pp) | 95% interval (pp) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in pairs:
        counts = [int(row[key]) for key in ("both_correct", "row_correct_facility_wrong",
                                           "row_wrong_facility_correct", "both_wrong")]
        disagreement = counts[1] + counts[2]
        lines.append(f"| {row['resolution']} | {' | '.join(map(str, counts))} | "
                     f"{disagreement}/{sum(counts)} ({100 * disagreement / sum(counts):.1f}%) | "
                     f"{row['facility_change_minus_row_change_pp']} | "
                     f"[{row['bootstrap_lo_pp']}, {row['bootstrap_hi_pp']}] |")

    lines.extend(["", "## Table 2", "",
                  "| Condition | Task | Correct | Accuracy | Change (pp) |",
                  "|---|---|---:|---:|---:|"])
    for row in effects:
        lines.append(f"| {row['resolution']} | {row['task']} | {row['correct']}/{row['total']} | "
                     f"{row['accuracy_pct']}% | {row['change_pp']} |")

    direction_totals = Counter((r["condition"], r["gold"]) for r in predictions)
    errors = Counter((r["condition"], r["gold"], r["answer"])
                     for r in predictions if r["correct"] == "0")
    lines.extend(["", "## Direction errors", "",
                  "| Condition | Gold | Correct/total | Incorrect answers |",
                  "|---|---|---:|---|"])
    for level in LEVELS:
        for gold in ("LEFT", "RIGHT"):
            total = direction_totals[level, gold]
            mistakes = {answer: count for (condition, expected, answer), count in errors.items()
                        if condition == level and expected == gold}
            right = total - sum(mistakes.values())
            detail = ", ".join(f"{answer}: {count}" for answer, count in sorted(mistakes.items()))
            lines.append(f"| {level} | {gold} | {right}/{total} ({100 * right / total:.1f}%) | {detail or '—'} |")
    lines.append(f"\nTotal direction errors: {sum(errors.values())}.")

    lines.extend(["", "## Figure 2 cases", "",
                  "| Sign | Facility | Condition | Gold | Row answer | Facility answer |",
                  "|---|---|---|---|---|---|"])
    for sign, arrow in (("f14", "bottom"), ("f16", "top")):
        for level in LEVELS:
            row = indexed[sign, arrow, level, "row"]
            facility = indexed[sign, arrow, level, "facility"]
            lines.append(f"| {sign} | {row['facility']} | {level} | {row['gold']} | "
                         f"{row['answer']} | {facility['answer']} |")
    (output / "paper-results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=PROJECT / "reproduced",
                        help="New directory for regenerated results")
    args = parser.parse_args()
    run("sign-formal/lock_inputs.py", "--check")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    shutil.copytree(ARCHIVE / "raw", output / "raw")
    run("pilot/evaluate.py", "--score-only", "--output", output,
        "--manifest", FORMAL / "manifest.csv", "--conditions", ",".join(LEVELS), "--directional")
    run("sign-formal/analyze.py", output)
    for name in ("predictions.csv", "summary.csv", "cases.csv", "paired-errors.csv",
                 "resolution-effects.csv", "error-cases.csv"):
        if read_csv(ARCHIVE / name) != read_csv(output / name):
            raise SystemExit(f"Regenerated {name} does not match the archived results.")
    write_report(output)
    print(f"Verified all six result tables. Paper results: {output / 'paper-results.md'}")


if __name__ == "__main__":
    main()

