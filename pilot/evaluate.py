"""Run Qwen via a local llama.cpp server and score the pilot."""
import argparse
import base64
import csv
import hashlib
import json
import re
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT.parent / ".hw3-runtime"
PROMPT = (
    "Look at the orange traffic cone and the tactile paving, the textured strip "
    "for pedestrians with visual impairments. Is the base of the orange traffic "
    "cone resting on that tactile paving? Answer with exactly YES or NO."
)
CONDITIONS = ("full", "boxed")
MODEL = "Qwen2.5-VL-3B-Instruct-Q4_K_M"


def parse_answer(raw):
    match = re.fullmatch(r"\s*(YES|NO)[.!]?\s*", raw, flags=re.IGNORECASE)
    return match.group(1).upper() if match else "INVALID"


def ask(endpoint, image, prompt=PROMPT):
    request = {
        "model": MODEL,
        "messages": [{"role": "user", "content": [
            {"type": "image_url", "image_url": {
                "url": "data:image/png;base64," + base64.b64encode(image).decode("ascii")}},
            {"type": "text", "text": prompt},
        ]}],
        "temperature": 0, "seed": 42, "max_tokens": 12,
        "cache_prompt": False,
    }
    request = urllib.request.Request(
        endpoint + "/v1/chat/completions", data=json.dumps(request).encode(),
        headers={"Content-Type": "application/json"},
    )
    started = time.perf_counter()
    with urllib.request.urlopen(request, timeout=180) as response:
        result = json.load(response)
    elapsed = time.perf_counter() - started
    if not result["choices"]:
        raise RuntimeError("Server returned no choices")
    return result, elapsed


def write_csv(path, records):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def score(rows, output):
    predictions, summaries, pairs = [], [], []
    for condition in CONDITIONS:
        for row in rows:
            key = f'{row["sample_id"]}_{condition}'
            saved = output / "raw" / f"{key}.json"
            if not saved.exists():
                raise RuntimeError(f"Missing response: {saved}")
            data = json.loads(saved.read_text(encoding="utf-8"))
            image = (ROOT / row[condition]).read_bytes()
            if data["image_sha256"] != hashlib.sha256(image).hexdigest() or data["prompt"] != PROMPT:
                raise ValueError(f"Cached response does not match the current image or prompt: {key}")
            raw = data["response"]["choices"][0]["message"]["content"] or ""
            answer = parse_answer(raw)
            predictions.append(dict(sample_id=row["sample_id"],pair_id=row["pair_id"],
                                    scene_id=row["scene_id"],condition=condition,gold=row["gold"],
                                    answer=answer,correct=int(answer==row["gold"]),
                                    elapsed_seconds=round(data["elapsed_seconds"],4),raw_answer=raw))
        selected = [r for r in predictions if r["condition"] == condition]
        positives = [r for r in selected if r["gold"] == "YES"]
        negatives = [r for r in selected if r["gold"] == "NO"]
        for pair_id in dict.fromkeys(r["pair_id"] for r in selected):
            items = [r for r in selected if r["pair_id"] == pair_id]
            if len(items) != 2 or {item["gold"] for item in items} != {"YES","NO"}:
                raise ValueError(f"Invalid pair: {pair_id}")
            pairs.append(dict(condition=condition,pair_id=pair_id,scene_id=items[0]["scene_id"],
                              on_answer=items[0]["answer"],beside_answer=items[1]["answer"],
                              both_correct=int(all(r["correct"] for r in items))))
        summaries.append(dict(
            condition=condition, images=len(selected), correct=sum(r["correct"] for r in selected),
            pairs=len(positives), both_correct=sum(r["both_correct"] for r in pairs if r["condition"]==condition),
            false_alarms=sum(r["answer"]=="YES" for r in negatives), beside_images=len(negatives),
            misses=sum(r["answer"]=="NO" for r in positives), on_images=len(positives),
            invalid=sum(r["answer"]=="INVALID" for r in selected),
            median_seconds=round(statistics.median(r["elapsed_seconds"] for r in selected),3),
        ))
    write_csv(output / "predictions.csv", predictions)
    write_csv(output / "pairs.csv", pairs)
    write_csv(output / "summary.csv", summaries)
    header = "| Condition | Image accuracy | Both images correct | False alarms | Misses | Invalid | Median seconds |"
    table = [header, "|---|---:|---:|---:|---:|---:|---:|"]
    for s in summaries:
        table.append(
            f'| {s["condition"]} | {s["correct"]}/{s["images"]} | '
            f'{s["both_correct"]}/{s["pairs"]} | {s["false_alarms"]}/{s["beside_images"]} | '
            f'{s["misses"]}/{s["on_images"]} | {s["invalid"]} | {s["median_seconds"]:.3f} |'
        )
    (output / "summary.md").write_text("\n".join(table)+"\n", encoding="utf-8")
    print("\n".join(table))


def infer(rows, args, endpoint, raw_dir, server=None):
    deadline = time.monotonic() + 180
    while True:
        if server is not None and server.poll() is not None:
            raise RuntimeError(f"Server exited ({server.returncode}). See {args.output / 'server.log'}")
        try:
            with urllib.request.urlopen(endpoint+"/health", timeout=2) as response:
                if json.load(response).get("status") == "ok":
                    break
        except (urllib.error.URLError, TimeoutError):
            if time.monotonic() >= deadline:
                raise RuntimeError(f"Server did not become ready. See {args.output / 'server.log'}")
        time.sleep(1)
    requests = ((row, condition) for row in rows for condition in CONDITIONS)
    if getattr(args, "directional", False):
        requests = ((row, condition) for condition in CONDITIONS for row in rows)
    for row, condition in requests:
        key = f'{row["sample_id"]}_{condition}'
        target = raw_dir / f"{key}.json"
        if target.exists():
            continue
        image = (ROOT / row[condition]).read_bytes()
        prompt = row.get("prompt", PROMPT)
        response, elapsed = ask(endpoint, image, prompt)
        temporary = target.with_suffix(".part")
        temporary.write_text(json.dumps(dict(
            sample_id=row["sample_id"],condition=condition,prompt=prompt,
            image_sha256=hashlib.sha256(image).hexdigest(),
            elapsed_seconds=elapsed,response=response,
        ), indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
        temporary.replace(target)
        print(f"{key}: {elapsed:.2f}s", flush=True)


def run(rows, args):
    raw_dir = args.output / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    endpoint = f"http://127.0.0.1:{args.port}"
    command = [str(args.server.resolve()), "-m", str(args.model.resolve()),
               "--mmproj", str(args.mmproj.resolve()), "--host", "127.0.0.1",
               "--port", str(args.port), "-ngl", str(args.gpu_layers),
               "-c", "3072", "-np", "1", "--alias", MODEL]
    with (args.output / "server.log").open("w", encoding="utf-8") as log:
        server = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
        try:
            infer(rows, args, endpoint, raw_dir, server)
        finally:
            if server.poll() is None:
                server.terminate()
                server.wait(timeout=10)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", type=Path)
    parser.add_argument("--model", type=Path, default=RUNTIME/"qwen.gguf")
    parser.add_argument("--model-name", default=MODEL)
    parser.add_argument("--mmproj", type=Path, default=RUNTIME/"mmproj.gguf")
    parser.add_argument("--output", type=Path, default=ROOT/"results")
    parser.add_argument("--manifest", type=Path, default=ROOT/"manifest.csv")
    parser.add_argument("--conditions", default="full,boxed")
    parser.add_argument("--prompt-file", type=Path)
    parser.add_argument("--port", type=int, default=8098)
    parser.add_argument("--gpu-layers", type=int, default=99)
    parser.add_argument("--use-running-server", action="store_true")
    parser.add_argument("--score-only", action="store_true")
    parser.add_argument("--directional", action="store_true")
    options = parser.parse_args()
    ROOT = options.manifest.resolve().parent
    CONDITIONS = tuple(options.conditions.split(","))
    MODEL = options.model_name
    if options.prompt_file:
        PROMPT = options.prompt_file.read_text(encoding="utf-8").strip()
        if not PROMPT:
            parser.error("--prompt-file must contain a question")
    with options.manifest.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    if options.use_running_server and not options.score_only:
        raw_dir = options.output / "raw"
        raw_dir.mkdir(parents=True, exist_ok=True)
        infer(rows, options, f"http://127.0.0.1:{options.port}", raw_dir)
    elif not options.score_only:
        if not options.server:
            parser.error("--server is required for inference")
        run(rows, options)
    if options.directional:
        sys.path.insert(0, str(RUNTIME.parent / "sign-pilot"))
        from score_signs import score_signs
        score_signs(ROOT, CONDITIONS, rows, options.output)
    else:
        score(rows, options.output)
