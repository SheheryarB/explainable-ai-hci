# Peer survey methodology

[Seven questions](questionnaire.md) · [Results](results.md) · [Aggregate counts](aggregate_results.json) · [Analysis script](../replication/analyse_survey.py)

## Sample and procedure

The student recruited peers by convenience sampling. The 23 December 2026 Google Forms export contained 73 complete submissions. All affirmed adult status and consent. There were no exact duplicate rows, although the form could not verify unique people. The invitation count is unknown, so a response rate cannot be calculated.

Respondents reported AI use, saw C01 as a text-based chart, in prose and as a what-if example, and rated each on the same five-point scale. They then chose one preferred format and answered one question about the model’s scope. The order was fixed. No professional expertise screen was included.

## Scoring

| Items | Measure | Rule |
| --- | --- | --- |
| 1–2 | Consent and AI use | Adult consent required. AI use is self-reported frequency, not a measure of expertise. |
| 3–5 | Perceived clarity | Group the two positive levels as clear, keep the midpoint separate and group both negative levels as unclear. |
| 6 | Preference | Count each choice separately. Nine chose no preference and zero chose none of these. |
| 7 | Scope | Only “How the study model reached a decision” is correct. Report uncertainty separately from the two unsupported inferences. |

All overall percentages use 73 as the denominator. Group counts refer to 58 daily and 10 weekly users. The other frequency categories appear only as totals. Comparisons between groups are exploratory.

## Reproducing the paired intervals

For each pair, the aggregate file records how many rated the first format higher, tied or lower across the five original response levels. A separate count records how many rated only the first or only the second format clear.

For prose versus chart, 13 marked only prose clear and 4 marked only the chart clear. The other 56 gave both the same binary classification. The gap is (13 − 4) / 73 × 100 = **12.3 percentage points**. This is distinct from the five-level comparison of 27 higher, 30 tied and 16 lower.

The script resamples paired differences of −1, 0 and +1 from their frequencies. It draws 73 differences with replacement for each of 10,000 samples and restarts NumPy’s generator at seed 1301 per contrast. The 2.5th and 97.5th percentiles of the mean differences give the exploratory 95% intervals. They do not adjust for multiple comparisons, sampling bias or fixed order.

## Interpretation and privacy

The shared scope question cannot identify which explanation caused an error. There were no case-specific quizzes, task times, interviews, satisfaction or usefulness ratings in this survey. The six-case study is a separate proposal.

The public files contain grouped counts only. No individual response records, timestamps, free text or contact details are included. The survey notice described an HCI course project. The available records document consent but do not verify departmental clearance.
