"""Summarize paired formal results, resampling at the photograph level."""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
from random import Random

LEVELS = ("full", "half", "quarter")
TASKS = ("row", "facility")


def write_csv(path, rows, columns):
    with path.open("w", encoding="utf-8", newline="") as stream:
        out = csv.DictWriter(stream, fieldnames=columns)
        out.writeheader()
        out.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    root = parser.parse_args().results
    with (root / "predictions.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    results = {(r["sign_id"], r["arrow"], r["task"], r["condition"]): r for r in rows}
    signs = sorted({r["sign_id"] for r in rows})
    arrows = [(s, arrow) for s in signs for arrow in ("top", "bottom")]
    assert len(results) == len(rows) == len(arrows) * len(LEVELS) * len(TASKS)
    total = len(arrows)

    def correct(key, task, level):
        return int(results[(*key, task, level)]["correct"])

    effect_rows = []
    pair_rows = []
    case_rows = []
    for level in LEVELS:
        differences = defaultdict(list)
        for task in TASKS:
            transitions = Counter((correct(key, task, "full"), correct(key, task, level)) for key in arrows)
            count = transitions[0, 1] + transitions[1, 1]
            effect_rows.append(dict(resolution=level, task=task, correct=count, total=total,
                                    accuracy_pct=round(100 * count / total, 3),
                                    change_pp=round(100 * (transitions[0, 1] - transitions[1, 0]) / total, 3),
                                    correct_to_wrong=transitions[1, 0], wrong_to_correct=transitions[0, 1]))
        joint = Counter()
        for key in arrows:
            row = results[(*key, "row", level)]
            facility = results[(*key, "facility", level)]
            row_correct = correct(key, "row", level)
            facility_correct = correct(key, "facility", level)
            joint[row_correct, facility_correct] += 1
            row_change = row_correct - correct(key, "row", "full")
            facility_change = facility_correct - correct(key, "facility", "full")
            differences[key[0]].append(facility_change - row_change)
            if not row_correct or not facility_correct:
                kind = "row_wrong" if not row_correct else "row_correct_facility_wrong"
                case_rows.append(dict(resolution=level, sign_id=key[0], arrow=key[1], kind=kind,
                                      facility=row["facility"], gold=row["gold"], row_answer=row["answer"],
                                      facility_answer=facility["answer"],
                                      row_at_full=results[(*key, "row", "full")]["answer"],
                                      facility_at_full=results[(*key, "facility", "full")]["answer"]))
        by_photo = [sum(differences[sign]) for sign in signs]
        rng = Random(42)
        estimates = sorted(100 * sum(rng.choices(by_photo, k=len(signs))) / total for _ in range(10000))
        pair_rows.append(dict(resolution=level, both_correct=joint[1, 1],
                              row_correct_facility_wrong=joint[1, 0], row_wrong_facility_correct=joint[0, 1],
                              both_wrong=joint[0, 0], facility_change_minus_row_change_pp=100 * sum(by_photo) / total,
                              bootstrap_lo_pp=estimates[249], bootstrap_hi_pp=estimates[9749]))

    write_csv(root / "resolution-effects.csv", effect_rows, list(effect_rows[0]))
    write_csv(root / "paired-errors.csv", pair_rows, list(pair_rows[0]))
    write_csv(root / "error-cases.csv", case_rows,
              ["resolution", "sign_id", "arrow", "kind", "facility", "gold", "row_answer",
               "facility_answer", "row_at_full", "facility_at_full"])


if __name__ == "__main__":
    main()

