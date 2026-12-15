"""Compute within-scene resolution effects from formal predictions."""
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "results"


def read_csv(name):
    with (ROOT/name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def bootstrap(deltas):
    rng = random.Random(42)
    n = len(deltas)
    draws = sorted(sum(rng.choices(deltas, k=n))/n for _ in range(10000))
    return draws[249], draws[9749]


def main():
    rows = read_csv("pairs.csv")
    pairs = {name: {} for name in ("full","half","quarter")}
    for row in rows:
        key = row["pair_id"]
        values = pairs[row["condition"]]
        if key in values:
            raise ValueError(f"Repeated pair: {key}")
        values[key] = int(row["both_correct"])
    full = pairs["full"]
    records = []
    for condition in ("half","quarter"):
        other = pairs[condition]
        if full.keys() != other.keys():
            raise ValueError("Pair IDs differ between resolution conditions")
        delta = [other[key]-full[key] for key in full]
        low,high = bootstrap(delta)
        records.append(dict(condition=condition,n=len(delta),lost=delta.count(-1),
                            gained=delta.count(1),unchanged=delta.count(0),
                            difference_pp=round(100*sum(delta)/len(delta),3),
                            bootstrap_low_pp=round(100*low,3),
                            bootstrap_high_pp=round(100*high,3)))
    with (ROOT/"resolution-effects.csv").open("w",encoding="utf-8",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    table = ["| Resolution vs. baseline | Pairs lost | Pairs gained | Unchanged | Difference | Paired 95% bootstrap CI |",
             "|---|---:|---:|---:|---:|---:|"]
    for row in records:
        table.append(f'| {row["condition"]} | {row["lost"]} | {row["gained"]} | {row["unchanged"]} | '
                     f'{row["difference_pp"]:+.1f} pp | '
                     f'{row["bootstrap_low_pp"]:+.1f} to {row["bootstrap_high_pp"]:+.1f} pp |')
    (ROOT/"resolution-effects.md").write_text("\n".join(table)+"\n",encoding="utf-8")
    print("\n".join(table))


if __name__ == "__main__":
    main()
