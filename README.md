# Explainable AI interfaces for non-expert users

**Muhammad Sheheryar** · University of the Punjab

Human–Computer Interaction · Research Idea 13 · 23 December 2026

## [Read the research paper (PDF, 11 pages)](docs/publications/paper.pdf)

When an AI model explains a mortgage decision, do people prefer the explanation they find clearest? In a survey of 73 peers, **plain language received the most positive clarity ratings**, while **the bar chart received the most votes** when respondents chose a format for a loan application.

### Supporting documents

| Document | Contents |
| --- | --- |
| [Presentation](docs/publications/presentation.pdf) · 11 slides | A worked mortgage example, the model audit and the survey findings |
| [Research proposal](docs/publications/proposal.pdf) · 2 pages | Design for a follow-up experiment comparing comprehension across six cases |
| [AI-use report](docs/publications/ai-use.pdf) · 1 page | How AI assisted the research, what the author contributed and how the results were checked |

## What the survey found

All 73 respondents saw the same mortgage case. They rated each explanation on a five-point clarity scale, then selected the format they would prefer in a loan application.

| Explanation | Rated somewhat or very clear | Preferred |
| --- | ---: | ---: |
| Bar chart | 32 (43.8%) | **31 (42.5%)** |
| Plain language | **41 (56.2%)** | 18 (24.7%) |
| What-if example | 30 (41.1%) | 15 (20.5%) |

Nine respondents (12.3%) had no preference. Each person could rate more than one explanation as clear.

**What did the score actually explain?** After seeing all three formats, 34 of 73 respondents (46.6%) correctly identified how the study model reached its decision. Another 21 inferred a real bank’s decision, five inferred whether the applicant would repay the loan and 13 were unsure.

## How the study worked

The research used [2024 public HMDA mortgage records](https://ffiec.cfpb.gov/data-browser/) from Philadelphia County, Pennsylvania. A class-weighted logistic regression model trained on 6,299 applications achieved 65.5% balanced accuracy and a ROC AUC of 0.713 on 1,558 held-out applications.

For six selected cases, the chart and plain-language explanation presented the same four [SHAP feature contributions](https://proceedings.neurips.cc/paper_files/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html). The what-if example showed how changing the debt-to-income ratio alone could reverse the model’s decision. The paper walks through case C01 in Appendix A.

## What remains open

The survey used one case in a fixed order and asked one comprehension question after all three explanations. It cannot establish which format best supports understanding. Most respondents used AI daily (58 of 73), which limits comparisons with less frequent users. The six-case participant experiment described in the proposal remains future work.

The public documents report aggregate findings. Individual responses and submission timestamps are excluded. All survey submissions recorded adult consent. The available records did not establish departmental clearance.
