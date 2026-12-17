"""Score left/right sign-reading questions and compare answers within an arrow."""
import csv
import hashlib
import json
import re


def write_table(path, rows, columns):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def score_signs(root, conditions, rows, output):
    predictions, cases, summaries = [], [], []
    for condition in conditions:
        pairs = {}
        for row in rows:
            sample = row["sample_id"]
            saved = json.loads((output/"raw"/f"{sample}_{condition}.json").read_text(encoding="utf-8"))
            image = (root/row[condition]).read_bytes()
            if saved["image_sha256"] != hashlib.sha256(image).hexdigest() or saved["prompt"] != row["prompt"]:
                raise ValueError(f"Input changed for {sample} {condition}")
            raw = saved["response"]["choices"][0]["message"]["content"] or ""
            match = re.fullmatch(r"\s*(LEFT|RIGHT)[.!]?\s*", raw, re.IGNORECASE)
            answer = match.group(1).upper() if match else "INVALID"
            entry = dict(sample_id=sample, sign_id=row["sign_id"], arrow=row["arrow"],
                         task=row["task"], facility=row["facility"], condition=condition,
                         gold=row["gold"], answer=answer, correct=int(answer==row["gold"]),
                         elapsed_seconds=round(saved["elapsed_seconds"],4), raw=raw)
            predictions.append(entry)
            pairs.setdefault((row["sign_id"],row["arrow"]),{})[row["task"]] = entry
        for task in ("row","facility"):
            entries = [p for p in predictions if p["condition"]==condition and p["task"]==task]
            summaries.append(dict(condition=condition,task=task,correct=sum(p["correct"] for p in entries),
                                  total=len(entries),invalid=sum(p["answer"]=="INVALID" for p in entries)))
        for pair in pairs.values():
            if pair["row"]["correct"] and not pair["facility"]["correct"]:
                row, facility = pair["row"], pair["facility"]
                cases.append(dict(condition=condition,sign_id=row["sign_id"],arrow=row["arrow"],
                                  facility=row["facility"],gold=row["gold"],row_answer=row["answer"],
                                  facility_answer=facility["answer"]))
    write_table(output/"predictions.csv", predictions, list(predictions[0]))
    write_table(output/"summary.csv", summaries, list(summaries[0]))
    write_table(output/"cases.csv", cases,
                ["condition","sign_id","arrow","facility","gold","row_answer","facility_answer"])
    lines = ["| Resolution | Task | Correct | Invalid |", "|---|---|---:|---:|"]
    lines.extend(f'| {s["condition"]} | {s["task"]} | {s["correct"]}/{s["total"]} | {s["invalid"]} |'
                 for s in summaries)
    (output/"summary.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print("\n".join(lines))
