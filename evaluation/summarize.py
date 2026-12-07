"""Compare several evaluation runs in one Markdown table and list every wrong case.

Usage (from the repository root, after the runs exist in evaluation/results/):
    python evaluation/summarize.py unseen-keyword unseen-m3 unseen-m4 unseen-final
"""

import csv
import json
import sys
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results"


def load(label):
    document = json.loads((RESULTS / f"{label}.json").read_text(encoding="utf-8"))
    with open(RESULTS / f"{label}_cases.csv", encoding="utf-8") as handle:
        return document, list(csv.DictReader(handle))


def seconds(value):
    return "n/a" if value is None else f"{value:.2f} s"


def main(labels):
    if not labels:
        sys.exit(__doc__)
    runs = {label: load(label) for label in labels}
    languages = sorted({lang for document, _ in runs.values() for lang in document["by_language"]})

    print("| Run | Code | Cases | F1 | Precision | Recall | Exact match | Count error | Median / worst request | s / review |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for label, (document, _) in runs.items():
        m, lat = document["metrics"]["overall"], document["latency"]
        print(f"| {label} | {document.get('code_version') or 'n/a'} | {m['cases']} | {m['f1']:.2f} | {m['precision']:.0%} | "
              f"{m['recall']:.0%} | {m['exact_match']:.0%} | {m['count_abs_error']} | "
              f"{seconds(lat['request_median_seconds'])} / {seconds(lat['request_max_seconds'])} | {lat['seconds_per_review']} |")

    print("\nF1 by language (number of cases):\n")
    counts = {lang: next(d["by_language"][lang]["cases"] for d, _ in runs.values() if lang in d["by_language"]) for lang in languages}
    print("| Run | " + " | ".join(f"{lang} ({counts[lang]})" for lang in languages) + " |")
    print("|---|" + "---|" * len(languages))
    for label, (document, _) in runs.items():
        cells = [f"{document['by_language'][lang]['f1']:.2f}" if lang in document["by_language"] else "–" for lang in languages]
        print(f"| {label} | " + " | ".join(cells) + " |")

    print("\nWrong cases (expected → actual):\n")
    for label, (_, cases) in runs.items():
        wrong = [case for case in cases if case["correct"] != "yes"]
        print(f"**{label}**: {len(wrong)} of {len(cases)} wrong")
        for case in wrong:
            failed = " (analysis failed)" if case["failed"] else ""
            print(f"- {case['case_id']} [{case['language']}] {case['review']}  \n"
                  f"  expected `{case['gold'] or 'none'}` → got `{case['predicted'] or 'none'}`{failed}")
        print()


if __name__ == "__main__":
    main(sys.argv[1:])
