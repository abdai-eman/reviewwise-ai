"""M4 evaluation: compare ReviewWise's complaint labels with hand-written gold labels.

Usage (from the repository root, with Ollama running):
    .venv/bin/python evaluation/run_eval.py --system keyword --label baseline-keyword
    .venv/bin/python evaluation/run_eval.py --system model --label m3-model
    .venv/bin/python evaluation/run_eval.py --system model --group-size 1 --label exp-group1

Final evaluation on new, unseen cases (see evaluation/README.md):
    .venv/bin/python evaluation/run_eval.py --system hybrid --cases evaluation/unseen_cases.csv --label unseen-final
    .venv/bin/python evaluation/run_eval.py --system model --code ../rw-m3 --cases evaluation/unseen_cases.csv --label unseen-m3

Each run writes evaluation/results/<label>.json (metrics) and <label>_cases.csv
(every case with gold and predicted labels) and prints a Markdown results row.
"""

import argparse
import inspect
import csv
import json
import re
import statistics
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from reviewwise.config import CATEGORIES  # noqa: E402

CASES = ROOT / "evaluation/cases.csv"
RESULTS = ROOT / "evaluation/results"

# Naive baseline: lowercase keyword prefixes per category, no AI. Deliberately simple.
KEYWORDS = {
    "slow_service": ["slow", "wait", "lent", "attendu", "attente", "langsam", "warten", "gewartet", "lues", "gewaart"],
    "cold_coffee": ["cold", "lukewarm", "froid", "tiède", "kalt", "lauwarm", "kal"],
    "high_prices": ["expensive", "price", "pricey", "cher", "prix", "teuer", "preis", "deier", "präisser"],
    "dirty_tables": ["dirty", "clean", "sticky", "sale", "propre", "schmutzig", "sauber", "dreckeg"],
    "incorrect_order": ["wrong", "instead", "falsch", "au lieu", "erreur"],
    "unfriendly_staff": ["rude", "unfriendly", "impoli", "désagréable", "unfreundlich", "net frëndlech"],
}


def load_cases(path=CASES, subset=None):
    with open(path, encoding="utf-8") as handle:
        cases = list(csv.DictReader(handle))
    for case in cases:
        case["gold"] = set(filter(None, case["gold_complaints"].split(";")))
        unknown = case["gold"] - set(CATEGORIES)
        if unknown:
            raise ValueError(f"{case['case_id']}: unknown gold category {unknown}")
    return [case for case in cases if subset in (None, "all", case["set"])]


def keyword_labels(text):
    lowered = text.lower()
    return {
        category for category, words in KEYWORDS.items()
        if any(re.search(r"(?<!\w)" + re.escape(word), lowered) for word in words)
    }


def run_keyword(cases):
    start = time.perf_counter()
    predictions = [keyword_labels(case["review"]) for case in cases]
    return predictions, {"total_seconds": time.perf_counter() - start, "request_seconds": [], "failures": 0, "ai_requests": 0}


def use_code(path):
    """Import the reviewwise package from another checkout, e.g. a worktree at tag M3-submission."""
    path = Path(path).resolve()
    if not (path / "reviewwise/pipeline.py").is_file():
        raise SystemExit(f"--code {path}: no reviewwise/pipeline.py there")
    for name in [name for name in sys.modules if name == "reviewwise" or name.startswith("reviewwise.")]:
        del sys.modules[name]
    sys.path.insert(0, str(path))
    return path


def code_version(path):
    try:
        return subprocess.run(["git", "-C", str(path), "describe", "--tags", "--always", "--dirty"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def run_model(cases, group_size=None, warmup=True, *, hybrid=False):
    from reviewwise import pipeline
    from reviewwise.pipeline import Review, analyze_reviews

    # Versions before the final candidate (M3, M4) have no hybrid switch: they are AI-only.
    options = {"hybrid": hybrid} if "hybrid" in inspect.signature(analyze_reviews).parameters else {}
    if hybrid and not options:
        raise SystemExit("This version of the code has no hybrid mode; use --system model.")

    timings = []
    original = pipeline.extract_group

    def timed(*args, **kwargs):
        started = time.perf_counter()
        try:
            return original(*args, **kwargs)
        finally:
            timings.append(time.perf_counter() - started)

    def fixed_groups(reviews):
        return (reviews[i:i + group_size] for i in range(0, len(reviews), group_size))

    groups = fixed_groups if group_size else pipeline.review_groups
    with patch.object(pipeline, "extract_group", timed), patch.object(pipeline, "review_groups", groups):
        if warmup:  # Exclude model load time from the measurements.
            analyze_reviews([Review(1, "Warm-up review.")], **options)
            timings.clear()
        reviews = [Review(number, case["review"]) for number, case in enumerate(cases, 1)]
        start = time.perf_counter()
        result = analyze_reviews(reviews, **options)
        total = time.perf_counter() - start
    if result.stop_reason:
        print(f"WARNING: analysis stopped early: {result.stop_reason}", file=sys.stderr)
    by_number = {a.review.number: {c.category for c in a.extraction.complaints} for a in result.analyses}
    failed = {f.review.number for f in result.failures} | {r.number for r in result.pending}
    # A review the app could not analyse counts as "no complaints found" (that is what the user sees).
    predictions = [by_number.get(number, set()) for number in range(1, len(cases) + 1)]
    for number in failed:
        cases[number - 1]["failed"] = True
    return predictions, {
        "total_seconds": total, "request_seconds": timings, "failures": len(failed),
        "ai_requests": result.ai_requests, "model": result.model_name, "model_digest": result.model_digest,
    }


def score(cases, predictions):
    tp = fp = fn = exact = detect = 0
    gold_counts = {c: 0 for c in CATEGORIES}
    pred_counts = {c: 0 for c in CATEGORIES}
    for case, predicted in zip(cases, predictions):
        gold = case["gold"]
        tp += len(gold & predicted)
        fp += len(predicted - gold)
        fn += len(gold - predicted)
        exact += gold == predicted
        detect += bool(gold) == bool(predicted)
        for c in gold:
            gold_counts[c] += 1
        for c in predicted:
            pred_counts[c] += 1
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    def top(counts):
        best = max(counts.values())
        return sorted(c for c, n in counts.items() if n == best and n > 0)

    return {
        "cases": len(cases),
        "exact_match": exact / len(cases),
        "complaint_detection_accuracy": detect / len(cases),
        "precision": precision, "recall": recall, "f1": f1,
        "tp": tp, "fp": fp, "fn": fn,
        "count_abs_error": sum(abs(gold_counts[c] - pred_counts[c]) for c in CATEGORIES),
        "gold_counts": gold_counts, "predicted_counts": pred_counts,
        "top_issue_gold": top(gold_counts), "top_issue_predicted": top(pred_counts),
    }


def latency(info, n_cases):
    times = info["request_seconds"]
    return {
        "total_seconds": round(info["total_seconds"], 2),
        "seconds_per_review": round(info["total_seconds"] / n_cases, 3),
        "request_median_seconds": round(statistics.median(times), 2) if times else None,
        "request_max_seconds": round(max(times), 2) if times else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--system", choices=["model", "keyword", "hybrid"], required=True)
    parser.add_argument("--label", required=True, help="Name for the result files, e.g. m3-model.")
    parser.add_argument("--set", default="all", help="Only cases whose set column has this value (default: all).")
    parser.add_argument("--cases", type=Path, default=CASES, help="Cases CSV (default: evaluation/cases.csv).")
    parser.add_argument("--code", type=Path, help="Evaluate the reviewwise code in another checkout, e.g. ../rw-m3.")
    parser.add_argument("--group-size", type=int, help="Experiment: fixed number of reviews per AI request.")
    parser.add_argument("--no-warmup", action="store_true")
    args = parser.parse_args()

    if args.group_size is not None and args.group_size < 1:
        parser.error("--group-size must be at least 1")
    cases = load_cases(args.cases, subset=args.set)
    if not cases:
        parser.error(f"no cases in {args.cases} for --set {args.set}")
    code = use_code(args.code) if args.code else ROOT
    if args.system == "keyword":
        predictions, info = run_keyword(cases)
    else:
        predictions, info = run_model(cases, args.group_size, warmup=not args.no_warmup, hybrid=args.system == "hybrid")

    sets = sorted({case["set"] for case in cases})
    metrics = {"overall": score(cases, predictions)}
    for name in sets:
        chosen = [(c, p) for c, p in zip(cases, predictions) if c["set"] == name]
        metrics[name] = score([c for c, _ in chosen], [p for _, p in chosen])

    by_language = {}
    for language in sorted({case["language"] for case in cases}):
        chosen = [(c, p) for c, p in zip(cases, predictions) if c["language"] == language]
        by_language[language] = score([c for c, _ in chosen], [p for _, p in chosen])

    RESULTS.mkdir(parents=True, exist_ok=True)
    document = {
        "label": args.label, "system": args.system, "group_size": args.group_size or "app default",
        "run_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "cases_file": args.cases.resolve().relative_to(ROOT).as_posix() if args.cases.resolve().is_relative_to(ROOT) else str(args.cases),
        "code_version": code_version(code) if args.system != "keyword" else None,
        "latency": latency(info, len(cases)),
        "failures": info["failures"], "ai_requests": info["ai_requests"],
        "model": info.get("model"), "model_digest": info.get("model_digest"),
        "metrics": metrics,
        "by_language": by_language,
    }
    (RESULTS / f"{args.label}.json").write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with open(RESULTS / f"{args.label}_cases.csv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case_id", "set", "language", "review", "gold", "predicted", "correct", "failed"])
        for case, predicted in zip(cases, predictions):
            writer.writerow([
                case["case_id"], case["set"], case["language"], case["review"],
                ";".join(sorted(case["gold"])), ";".join(sorted(predicted)),
                "yes" if case["gold"] == predicted else "NO", "yes" if case.get("failed") else "",
            ])

    print("| Run | Set | Exact match | Precision | Recall | F1 | Count error | Top issue | s/review |")
    print("|---|---|---|---|---|---|---|---|---|")
    for name, m in metrics.items():
        top_ok = "correct" if m["top_issue_predicted"] == m["top_issue_gold"] else "wrong: " + ", ".join(m["top_issue_predicted"])
        print(f"| {args.label} | {name} ({m['cases']}) | {m['exact_match']:.0%} | {m['precision']:.0%} | "
              f"{m['recall']:.0%} | {m['f1']:.2f} | {m['count_abs_error']} | {top_ok} | {document['latency']['seconds_per_review']} |")
    print(f"\nFailures: {info['failures']} · AI requests: {info['ai_requests']} · latency: {document['latency']}")
    print(f"Saved evaluation/results/{args.label}.json and {args.label}_cases.csv")


if __name__ == "__main__":
    main()
