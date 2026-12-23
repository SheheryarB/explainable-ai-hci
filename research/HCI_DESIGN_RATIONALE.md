# Why show one decision three ways?

[Research paper](../docs/publications/paper.pdf) · [Survey questions](../evaluation/questionnaire.md) · [Numbered references](REFERENCES.md)

A person looking at a mortgage score may want to know which factor mattered most, what a negative number means or what would change the outcome. These are different questions. We designed the explanations around them, following the user-centred approach in references 1, 5 and 18.

## The design decisions

| User question | Interface choice | Trade-off and proposed test |
| --- | --- | --- |
| Which input had the largest effect? | Signed bars share a zero baseline. Numeric labels give the amount even when a bar is short. | Comparing lengths may be quick for experienced chart readers. Ask readers to find the largest negative contribution and record accuracy and time. |
| What does a negative contribution mean? | Short sentences use “added” and “subtracted” with the same numbers as the chart. | Words make direction explicit but readers must compare several sentences. Use the same task and rounding across both formats. |
| What would reverse the decision? | The what-if view changes the debt ratio alone and shows the new score and label. | A small model change may seem like a real lending rule. Ask which input changed and whether a bank must reach the same decision. |
| How much can I infer? | The simulator identifies a research model, shows the zero threshold and distinguishes points from probability. | Test whether people can explain a prediction without assuming that it establishes creditworthiness. |

## Case C01

The model starts at **+21.7 points**. Income adds 2.7 and the loan amount adds 3.9. Loan-to-value subtracts 4.0 and debt-to-income subtracts 19.3. The model computes **+4.9** before rounding the displayed components individually. The displayed sum differs by 0.1.

The [chart](../assets/loan-explorer.png) and [prose](../assets/plain-language.png) present the same evidence. The [what-if view](../assets/what-if.png) changes the debt ratio from 41% to 42%. At −6.3 points the model switches to “Not approved”. This change depends on the chosen encoding of debt categories. It establishes no causal effect on an actual lender’s decision.

## What the peer survey tells us

The survey used a text-based chart in Google Forms. Respondents did not operate the simulator. References 9–12 motivate separating stated preference from task performance.

- **Clarity.** 41 of 73 rated prose clear. The same respondents could rate multiple formats clear.
- **Preference.** The chart led with 31 choices. A product team using preference alone would have selected a different format from one using positive clarity ratings.
- **Mental models.** After all three explanations, 26 responses inferred a real lender action or a repayment outcome. Another 13 were unsure. The answers suggest possible misunderstandings, but the survey did not ask respondents to explain their reasoning.

## What to test next

The [follow-up proposal](../docs/publications/proposal.pdf) varies the order of six cases and collects accuracy, time, usefulness, satisfaction and interviews. Its primary comparison is chart versus prose. The counterfactual changes information content as well as presentation, so its results require a separate interpretation.

A stronger pilot item for chart and prose would ask, “Which input lowered the score most, and by how many points?” For C01, the answer is debt-to-income, by 19.3 points. The reader must consult the evidence rather than repeat a threshold from the briefing. This item was **not** part of the peer survey.

Before claiming accessibility or reduced cognitive load, test keyboard and screen-reader use, reading at high zoom, interpretation without colour, and perceived effort with the intended users. The current survey measured none of those outcomes.
