"""Fit the HMDA demonstration model and reproduce the report's technical audit."""
import argparse
from collections import Counter
import csv
import hashlib
from html import escape
from itertools import permutations
import json
from pathlib import Path
import re

import numpy as np

from study_helpers import LABELS, STYLES, evidence, questions, study_orders

URL = ("https://ffiec.cfpb.gov/v2/data-browser-api/view/csv?"
       "years=2024&counties=42101&actions_taken=1,2,3&loan_purposes=1")
FEATURES = ("Annual income", "Loan amount", "Loan-to-value ratio", "Debt-to-income ratio")
DEBT = ("<20%", "20%-<30%", "30%-<36%", *(f"{i}%" for i in range(36, 50)),
        "50%-60%", ">60%")
COLUMNS = ("income_thousand_usd", "loan_amount_usd", "reported_cltv_percent",
           "debt_band_index", "reported_approval")
HASH_SALT = "HMDA-Idea13-1301"
ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract(source, features_path, provenance_path):
    filters = {"loan_type": "1", "lien_status": "1", "occupancy_type": "1",
               "construction_method": "1", "total_units": "1",
               "reverse_mortgage": "2", "open-end_line_of_credit": "2",
               "business_or_commercial_purpose": "2"}
    counts = Counter()
    cleaned = []
    with source.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            counts["downloaded"] += 1
            assert (row["activity_year"], row["county_code"], row["loan_purpose"]) == ("2024", "42101", "1")
            assert row["action_taken"] in {"1", "2", "3"}
            if any(row[field] != value for field, value in filters.items()):
                counts["outside_cohort"] += 1
                continue
            try:
                income = float(row["income"])
                amount = float(row["loan_amount"])
                cltv = float(row["loan_to_value_ratio"])
                debt_text = row["debt_to_income_ratio"]
                debt = DEBT.index(f"{debt_text}%" if debt_text.isdecimal() else debt_text)
            except ValueError:
                counts["missing_or_unusable"] += 1
                continue
            if not all(np.isfinite(value) and value > 0 for value in (income, amount, cltv)):
                counts["missing_or_unusable"] += 1
                continue
            cleaned.append((income, amount, cltv, debt, int(row["action_taken"] in {"1", "2"})))
    with features_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(sorted(cleaned))
    provenance_path.write_text(json.dumps({
        "source_url": URL, "raw_sha256": checksum(source), "features_sha256": checksum(features_path),
        "counts": dict(counts), "retained": len(cleaned), "local_filters": filters,
    }, indent=2) + "\n", encoding="utf-8")


def split_key(profile):
    vector = ",".join(format(value, ".15g") for value in profile)
    return int(hashlib.sha256(f"{HASH_SALT}:{vector}".encode()).hexdigest()[:16], 16)


def fit(train, labels):
    center = train.mean(axis=0)
    scale = train.std(axis=0)
    assert (scale > 0).all()
    x = np.column_stack([np.ones(len(train)), (train - center) / scale])
    # Give each observed outcome class equal total weight for the demonstration.
    class_weights = len(labels) / (2 * np.bincount(labels))
    row_weights = class_weights[labels] / len(labels)
    weights = np.zeros(x.shape[1])
    for iterations in range(1, 4001):
        probability = 1 / (1 + np.exp(-np.clip(x @ weights, -50, 50)))
        penalty = .002 * np.r_[0., weights[1:]]
        gradient = x.T @ ((probability - labels) * row_weights) + penalty
        if np.max(np.abs(gradient)) < 1e-9:
            break
        weights -= .3 * gradient
    else:
        raise RuntimeError("Logistic optimisation did not converge")
    return center, scale, weights, iterations


def evaluate(scores, observed):
    predicted = scores >= 0
    approve = observed == 1
    tn, fp = np.sum(~approve & ~predicted), np.sum(~approve & predicted)
    fn, tp = np.sum(approve & ~predicted), np.sum(approve & predicted)
    positive, negative = tp + fn, tn + fp
    pairs = scores[approve, None] - scores[~approve]
    return {
        "n": len(observed), "reported_approved": int(positive), "reported_denied": int(negative),
        "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
        "accuracy": float((tp + tn) / len(observed)),
        "balanced_accuracy": float((tp / positive + tn / negative) / 2),
        "majority_accuracy": float(max(positive, negative) / len(observed)),
        "roc_auc": float(np.mean(pairs > 0) + .5 * np.mean(pairs == 0)),
    }


def decision(points):
    return "Approved" if points >= 0 else "Not approved"


def profile_text(profile):
    income, amount, cltv, debt = profile
    return (f"USD {income * 1000:,.0f}", f"USD {amount:,.0f}",
            f"{cltv:.2f}%", DEBT[int(debt)])


def build_cases(test, center, scale, weights):
    base = 100 * weights[0]
    coefficients = weights[1:]

    def score(profile):
        return float(base + 100 * np.dot((profile - center) / scale, coefficients))

    # Cases and changes use exact published DTI values only (36% through 49%).
    options = {True: [], False: []}
    for profile in np.unique(test, axis=0):
        original_debt = int(profile[3])
        if not 3 <= original_debt <= 16:
            continue
        original = score(profile)
        if abs(original) < 2:
            continue
        candidates = []
        for debt in range(3, 17):
            changed = profile.copy()
            changed[3] = debt
            revised = score(changed)
            if (original >= 0) != (revised >= 0) and abs(revised) >= 2:
                candidates.append((abs(debt - original_debt), debt, revised))
        if candidates:
            delta, debt, revised = min(candidates)
            options[original >= 0].append((abs(original), split_key(profile), profile, delta, debt, revised))
    cases = []
    assert all(len(group) >= 3 for group in options.values())
    for target in (5, 16, 27):
        for approved in (True, False):
            group = options[approved]
            selected = min(range(len(group)), key=lambda i: (abs(group[i][0] - target), group[i][1]))
            _, _, profile, delta, debt, revised = group.pop(selected)
            original = score(profile)
            values = 100 * (profile - center) / scale * coefficients
            assert abs(original - base - sum(values)) < 1e-9
            # Average marginal additions over all 24 feature orderings.
            contributions = np.zeros(4)
            for order in permutations(range(4)):
                context = center.copy()
                previous = score(context)
                for feature in order:
                    context[feature] = profile[feature]
                    updated = score(context)
                    contributions[feature] += (updated - previous) / 24
                    previous = updated
            error = float(np.max(np.abs(contributions - values)))
            assert error < 1e-9
            cases.append({
                "case": f"C{len(cases) + 1:02}", "profile": profile.tolist(), "display": profile_text(profile),
                "model_points": original, "label": decision(original), "reference_points": float(base),
                "contributions": values.tolist(), "counterfactual_debt_percent": int(DEBT[debt][:-1]),
                "counterfactual_points": revised, "changed_label": decision(revised),
                "change_percentage_points": delta, "max_shap_coalition_error": error,
            })
    return cases


def card(case, style):
    facts = "".join(f"<tr><th scope='row'>{name}</th><td>{escape(value)}</td></tr>"
                    for name, value in zip(FEATURES, case["display"]))
    details = (f"<table>{facts}</table><p>Model score <b>{case['model_points']:+.1f}</b> · "
               f"<b>{case['label']}</b> · Approval starts at 0 points.</p>")
    if style == 2:
        return (details + f"<p>If debt payments were {case['counterfactual_debt_percent']}% of "
                f"income, holding the other fields fixed, the model would score this case "
                f"<b>{case['counterfactual_points']:+.1f}</b> and label it "
                f"<b>{case['changed_label']}</b>.</p>")
    values = case["contributions"]
    reference = (f"<p>Reference score {case['reference_points']:+.1f} model points. "
                 "Each contribution is measured against the training-data reference.</p>")
    if style == 3:
        return details + "<p>" + " ".join(
            f"{name} {'added' if value >= 0 else 'subtracted'} {abs(value):.1f} points."
            for name, value in zip(FEATURES, values)
        ) + "</p>" + reference
    scale = 49 / max(abs(value) for value in values)
    bars = []
    for name, value in zip(FEATURES, values):
        width = abs(value) * scale
        left = 50 - width if value < 0 else 50
        color = "#98432c" if value < 0 else "#305b8c"
        bars.append(f"<li><span>{name}</span><div class='bar' aria-hidden='true'>"
                    f"<i style='left:{left:.3f}%;width:{width:.3f}%;background:{color}'></i></div>"
                    f"<b>{value:+.1f} points</b></li>")
    return details + "<ul class='chart'>" + "".join(bars) + "</ul>" + reference


def write_materials(cases, output):
    sections = []
    for index, case in enumerate(cases):
        quiz, case["answer_key"] = questions(index, case["model_points"])
        chart, prose = card(case, 0), card(case, 3)
        chart_values = [float(value) for value in re.findall(r"<b>([+-]\d+\.\d+) points</b>", chart)]
        prose_values = [float(value) * (-1 if verb == "subtracted" else 1)
                        for verb, value in re.findall(r"(added|subtracted) (\d+\.\d+) points", prose)]
        assert len(chart_values) == 4 and chart_values == prose_values
        for style in STYLES:
            sections.append(f"<section><h2>{case['case']} · {LABELS[style]}</h2>{card(case, style)}</section>")
        sections.append(f"<section><h2>{case['case']} · Questions</h2>{quiz}</section>")
    page = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>HMDA mortgage explanation study cards</title><style>
body{font:17px/1.55 system-ui;max-width:48rem;margin:2rem auto;padding:0 1rem;color:#192734}
section{border-top:1px solid #aab9c6;padding:1rem 0}th,td{text-align:left;padding:.2rem .6rem}
.chart{list-style:none;padding:0}.chart li{display:grid;grid-template-columns:10rem 1fr 7rem;gap:.5rem;align-items:center}
.bar{position:relative;height:1rem;background:linear-gradient(90deg,transparent 49.8%,#64748b 50%,transparent 50.2%)}
.bar i{position:absolute;height:.65rem;top:.175rem}.chart b{text-align:right}
@media(max-width:35rem){.chart li{grid-template-columns:1fr auto}.bar{grid-column:1/-1;grid-row:auto}}
@media print{section{break-before:page}}</style></head><body><main>
<h1>Mortgage decision explanations</h1>
<p>Facilitator copy. Show only the assigned explanation for each case. Case inputs come from public
U.S. mortgage records. The study model generates the displayed decisions and hypothetical changes.
Its outputs carry no financial consequences. Debt-to-income ratio is the share of income used for debt
payments. Loan-to-value ratio compares mortgage debt secured by the home with the home's value.</p>
""" + "".join(sections) + "</main></body></html>"
    (output / "HMDA_Three_Condition_Cards.html").write_text(page, encoding="utf-8")
    orders = list(study_orders())
    assert len(orders) == 18
    assert Counter(pair for order in orders for pair in order) == Counter(
        {(style, i): 6 for style in STYLES for i in range(6)})
    assert Counter((p, i) for order in orders for p, (_, i) in enumerate(order)) == Counter(
        {(p, i): 3 for p in range(6) for i in range(6)})
    assert all({i for _, i in order} == set(range(6)) for order in orders)
    text = "\n".join(f"{n:02}  " + " | ".join(
        f"{LABELS[style]} {cases[i]['case']} (key {cases[i]['answer_key']})" for style, i in order
    ) for n, order in enumerate(orders, 1))
    (output / "HMDA_Allocation_and_Key.txt").write_text(
        "FACILITATOR COPY · 18 assignments in trial order\n\n" + text + "\n", encoding="utf-8")
    return len(orders)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, help="Official HMDA download, to regenerate the analysis extract")
    parser.add_argument("--data", type=Path)
    parser.add_argument("--provenance", type=Path)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if not __debug__:
        parser.error("Run without -O so the audit checks are active.")
    folder = args.output if args.raw else ROOT / "data"
    args.data = args.data or folder / "hmda.csv"
    args.provenance = args.provenance or folder / "provenance.json"
    if args.raw:
        protected = {(ROOT / "data" / name).resolve() for name in ("hmda.csv", "provenance.json")}
        if {args.data.resolve(), args.provenance.resolve()} & protected:
            parser.error("Regenerate into a separate output directory.")
        extract(args.raw, args.data, args.provenance)
    provenance = json.loads(args.provenance.read_text(encoding="utf-8"))
    assert checksum(args.data) == provenance["features_sha256"]
    data = np.loadtxt(args.data, delimiter=",", skiprows=1)
    assert len(data) == provenance["retained"]
    profile, observed = data[:, :4], data[:, 4].astype(int)
    test = np.array([split_key(row) % 5 == 0 for row in profile])
    assert not set(map(tuple, profile[test])) & set(map(tuple, profile[~test]))
    center, scale, weights, iterations = fit(profile[~test], observed[~test])
    scores = 100 * (weights[0] + ((profile[test] - center) / scale) @ weights[1:])
    cases = build_cases(profile[test], center, scale, weights)
    verified_allocations = write_materials(cases, args.output)
    audit = {
        "dataset": provenance, "numpy": np.__version__, "split_salt": HASH_SALT,
        "training_n": int((~test).sum()), "training_approved": int(observed[~test].sum()),
        "training_mean": center.tolist(), "training_sd": scale.tolist(), "weights": weights.tolist(),
        "gradient_iterations": iterations, "test": evaluate(scores, observed[test]),
        "hmda_cases": cases, "verified_allocations": verified_allocations,
        "secondary_summary_contrasts": evidence(),
    }
    (args.output / "HMDA_Audit_Results.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"training": audit["training_n"], "test": audit["test"], "data": provenance,
                      "cases": [(c["case"], c["display"], round(c["model_points"], 1),
                                 c["counterfactual_debt_percent"], round(c["counterfactual_points"], 1))
                                for c in cases]}, indent=2))


if __name__ == "__main__":
    main()
