"""Reproduce descriptive survey results from counts, without reading individual records."""
import json
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parents[1] / "evaluation" / "aggregate_results.json"


def intervals(comparison, n):
    """Bootstrap the paired difference in shares rated somewhat or very clear."""
    minus = comparison["second_only_clear"]
    plus = comparison["first_only_clear"]
    # A pair contributes 0 if both formats receive the same binary assessment.
    differences = np.repeat([-1, 0, 1], [minus, n - plus - minus, plus])
    rng = np.random.default_rng(1301)
    means = rng.choice(differences, size=(10_000, n)).mean(axis=1)
    low, high = np.percentile(means * 100, [2.5, 97.5])
    return differences.mean() * 100, low, high


def analyse(data):
    n = data["n"]
    print(f"# Peer survey results\n\n{n} complete submissions. Percentages use all {n} responses.")
    clear = {}
    print("\n## Clarity\n\n| Format | Unclear | Neutral | Clear | Share clear |")
    print("| --- | ---: | ---: | ---: | ---: |")
    for label, counts in data["ratings"].items():
        if len(counts) != 5 or sum(counts) != n:
            raise ValueError(label)
        clear[label] = sum(counts[3:])
        print(f"| {label} | {sum(counts[:2])} | {counts[2]} | {clear[label]} | {clear[label]/n:.1%} |")
    for key, title in [("preference", "Preferred format"), ("scope", "Understanding"),
                       ("use", "AI use")]:
        if sum(data[key].values()) != n:
            raise ValueError(key)
        print(f"\n## {title}\n\n| Answer | Count | Share |\n| --- | ---: | ---: |")
        for answer, count in data[key].items():
            print(f"| {answer} | {count} | {count/n:.1%} |")
    print("\n## Paired comparisons\n")
    print("Higher, tied and lower compare the first rating with the second on all five levels.")
    print("The gap compares the two shares rated clear, in percentage points. Intervals are exploratory.\n")
    print("| First / second | Higher | Tied | Lower | Gap | 95% interval |")
    print("| --- | ---: | ---: | ---: | ---: | ---: |")
    for key, c in data["comparisons"].items():
        a, b = key.split("/")
        hi, tie, lo = c["higher"], c["tied"], c["lower"]
        x, y = c["first_only_clear"], c["second_only_clear"]
        if hi + tie + lo != n or clear[a] - clear[b] != x - y or x > hi or y > lo:
            raise ValueError(key)
        delta, low, high = intervals(c, n)
        print(f"| {key} | {hi} | {tie} | {lo} | {delta:+.1f} | {low:+.1f} to {high:+.1f} |")
    print("\n## Preference counts by AI use\n")
    print("Small and uneven groups limit these comparisons. Counts cover daily and weekly users only.\n")
    print("| AI use | Group size | Chart | Prose | What-if | No preference |")
    print("| --- | ---: | ---: | ---: | ---: | ---: |")
    for group, counts in data["preference_by_use"].items():
        total = data["use"][group]
        if sum(counts.values()) != total:
            raise ValueError(group)
        labels = ["A — Bar chart", "B — In words", "C — What-if example", "No preference"]
        print(f"| {group} | {total} | " + " | ".join(str(counts[k]) for k in labels) + " |")


if __name__ == "__main__":
    analyse(json.loads(DATA.read_text(encoding="utf-8")))
