"""Planned six-case materials and the separate Kuhl et al. calculation."""
import math
from itertools import permutations

STYLES = (0, 3, 2)
LABELS = {0: "Chart", 3: "Prose", 2: "Counterfactual"}
# Kuhl et al. (2023), §4.2. Published means and standard errors, out of 10.
PUBLISHED = {"control": (6.700, .548), "upward": (6.615, .261),
             "downward": (5.241, .390), "mixed": (6.000, .342)}


def study_orders():
    for order_index, order in enumerate(permutations(STYLES)):
        offsets = (0, 1) if order_index < 3 else (1, 0)
        for rotation in range(3):
            yield [(style, 2 * ((block + rotation) % 3) + offset)
                   for block, style in enumerate(order) for offset in offsets]


def questions(index, original_score):
    item_type = index % 3
    if item_type == 0:
        target = abs(original_score) + 5 if index == 0 else -abs(original_score) - 5
        prompt = f"If another fictional profile scored {target:+.1f}, what label would this model show?"
        options = ("Approved", "Not approved", "The model gives no label")
        answer = 0 if target >= 0 else 1
    elif item_type == 1:
        prompt = "What does the explanation establish about this application?"
        options = ("Its actual chance of repayment", "Something about the simulated model's decision",
                   "Whether a real lender must approve it")
        answer = 1
    else:
        prompt = "What happens if the model gets exactly the same four inputs again?"
        options = ("It may return a different score just because time passed",
                   "The explanation changes the inputs", "The score stays the same")
        answer = 2
    rotation = index // 2
    correct_option = options[answer]
    options = options[rotation:] + options[:rotation]
    answer = options.index(correct_option)
    choices = "".join(f"<li>{option}</li>" for option in (*options, "Unsure"))
    return (
        f"<p>{prompt}</p><ol type='A'>{choices}</ol>"
        "<p>In one sentence, explain your choice. Which part of the card helped, if any?</p>"
        "<p>How useful was the explanation for understanding this decision? "
        "1 (not at all useful) to 7 (extremely useful).</p>"
        "<p>How satisfied were you with the explanation? "
        "1 (not at all satisfied) to 7 (extremely satisfied).</p>",
        "ABC"[answer],
    )


def evidence():
    comparisons = {}
    for other in ("downward", "control"):
        a, sa = PUBLISHED["upward"]
        b, sb = PUBLISHED[other]
        difference = a - b
        margin = 1.96 * math.hypot(sa, sb)
        comparisons[f"upward_minus_{other}"] = {
            "mean_difference_out_of_10": round(difference, 3),
            "approximate_unadjusted_95_percent_interval":
                [round(difference - margin, 3), round(difference + margin, 3)],
        }
    return comparisons
