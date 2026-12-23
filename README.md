# Explainable AI interfaces for non-expert users

**Muhammad Sheheryar** · University of the Punjab · HCI Research Idea 13 · 23 December 2026

## [Read the research paper (PDF, 11 pages)](docs/publications/paper.pdf)

[Presentation](docs/publications/presentation.pdf) · [Research proposal](docs/publications/proposal.pdf) · [AI-use report](docs/publications/ai-use.pdf) · [Run the simulator locally](#run-the-simulator-locally)

Which explanation of an AI mortgage decision would you choose? In a survey of 73 peers, **plain language received the most positive clarity ratings**, but **the bar chart received the most votes**. Only 34 respondents correctly identified what the model’s decision could tell them.

## Research materials

| To explore | Start here |
| --- | --- |
| Why the interfaces differ | [HCI design rationale](research/HCI_DESIGN_RATIONALE.md) · [25 references](research/REFERENCES.md) |
| What peers saw | [Seven-question survey](evaluation/questionnaire.md) · [Procedure and scoring](evaluation/survey_methodology.md) |
| What the responses show | [Results and paired intervals](evaluation/results.md) · [Aggregate counts](evaluation/aggregate_results.json) |
| How to reproduce the results | [Replication guide](replication/README.md) · [Mortgage data and model](research/DATASET.md) |

The replication package includes a five-column extract of public mortgage data. Survey calculations use grouped counts only. The [verification script](replication/verify.py) checks both analyses offline once NumPy is installed.

## One loan, three explanations

In case **C01**, the model approved a $345,000 mortgage with a score of **+4.9**. The threshold is zero. The longest bar shows that the applicant’s debt payments relative to income reduced the score by 19.3 points.

![The local simulator showing C01 at 41% debt-to-income. The chart shows contributions of +2.7 for income, +3.9 for loan amount, −4.0 for loan-to-value and −19.3 for debt-to-income.](assets/loan-explorer.png)

| In words | What if? |
| --- | --- |
| The same four contributions appear as sentences. | Increasing the debt ratio from 41% to 42% changes the score to **−6.3** and reverses the decision. |
| [![The written explanation starts with a reference score of +21.7 and explains how the four inputs change it.](assets/plain-language.png)](assets/plain-language.png) | [![The what-if view compares +4.9 with −6.3 while holding all other inputs fixed.](assets/what-if.png)](assets/what-if.png) |

These screenshots show the local simulator. The survey presented a text-based bar chart, prose and a what-if explanation in Google Forms. Appendix A of the paper walks through the calculations.

## How the study worked

![Methodology diagram. Of 15,098 HMDA records, 7,857 were eligible. The model trained on 6,299 and was tested on 1,558. Six cases were audited, and 73 survey responses concerned C01 alone.](assets/methodology.png)

1. **Fit and test the model.** We used [public HMDA mortgage records](https://ffiec.cfpb.gov/data-browser/) from Philadelphia County, Pennsylvania, in 2024. Class-weighted logistic regression achieved 65.5% balanced accuracy and a ROC AUC of 0.713. Lenders had approved 489 of the model’s 561 denials, so readers should treat the scores as research outputs.
2. **Check the explanations.** Across six selected test cases, all 24 [SHAP feature contributions](https://proceedings.neurips.cc/paper_files/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html) matched between chart and prose. Each case had a change in debt-to-income ratio that reversed the model decision. The size of that effect depends on how the model encodes debt categories.
3. **Ask readers about C01.** Everyone saw the same three formats in the same order. Respondents rated each format on a five-point scale, picked a preference and answered one question about what the example established.

## Survey findings

### Clarity and preference

**41 of 73** respondents rated prose somewhat or very clear. **31 of 73** chose the chart for a loan application, the largest share of votes.

![Among 73 responses, the chart received 32 clear ratings and 31 preferences, prose 41 and 18, and the what-if example 30 and 15. Nine had no preference.](assets/clarity-preference.png)

### Understanding the model’s limits

**34 of 73 (46.6%)** recognised that the example explained how the study model reached its decision. Another 26 inferred a bank decision or a repayment outcome. The remaining 13 were unsure.

![Responses to the shared understanding question. Model decision 34, bank decision 21, repayment 5 and unsure 13.](assets/understanding.png)

<details>
<summary>View the survey counts and percentages as tables</summary>

| Explanation | Rated somewhat or very clear | Preferred |
| --- | ---: | ---: |
| Bar chart | 32 (43.8%) | 31 (42.5%) |
| Plain language | 41 (56.2%) | 18 (24.7%) |
| What-if example | 30 (41.1%) | 15 (20.5%) |
| No preference | — | 9 (12.3%) |

| Interpretation | Responses |
| --- | ---: |
| How the model decided | 34 (46.6%) |
| Whether a real bank would approve | 21 (28.8%) |
| Whether the borrower would repay | 5 (6.8%) |
| Unsure | 13 (17.8%) |

</details>

### What remains open

One shared question after all three formats cannot establish which format best supports comprehension. Most respondents used AI daily (58 of 73), which limits comparisons with less frequent users. The [proposed six-case experiment](docs/publications/proposal.pdf) would vary the order and measure understanding after each case.

The public documents report aggregate findings. Individual responses and submission timestamps are excluded. All survey submissions recorded adult consent. The available records did not establish departmental clearance.

## Run the simulator locally

**Offline option.** [Download the repository ZIP](https://github.com/SheheryarB/explainable-ai-hci/archive/refs/heads/main.zip), extract it and open `docs/index.html` in a browser. Keep the files in `docs` together. The simulator uses the fitted model parameters bundled with the project and needs no internet connection after download.

**Localhost option.** With Git and Python 3 installed, run the following commands in a terminal. If you already downloaded the project, open a terminal in the extracted folder containing `README.md` and run only the last command.

```sh
git clone https://github.com/SheheryarB/explainable-ai-hci.git
cd explainable-ai-hci
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

On Windows, use `py -3` in place of `python` if needed. On macOS or Linux, use `python3`. Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) on the same computer. Press **Ctrl+C** in the terminal to stop the server.

**Try it.** Select **C01**, switch between **Bar chart** and **In words**, then choose **What if?** and **Try 42% debt-to-income**. The decision should change from Approved to Not approved. Select **Reset case** to return to 41%.

**Optional verification.** From the repository root, run `node tests/verify.cjs` with Node.js installed. The test checks the original scores, feature contributions, six what-if examples and all 84 slider positions. Python and Node.js are both optional when opening the HTML file directly.
