# Explainable AI interfaces for non-expert users

An interactive HCI research demonstration by Muhammad Sheheryar, University of the Punjab.

## Try the mortgage explorer

Open [docs/index.html](docs/index.html) locally in a browser after downloading the repository. No package installation or server is required.

1. Choose C01. At 41% debt-to-income, the study model approves the application at +4.9 points.
2. Switch between **Bar chart** and **In words**. Both explain the same four contributions.
3. Choose **What if?** and try 42%. The score falls to −6.3 and the model changes its decision. Reset the case to return to the original inputs.

## Evidence and limits

Six selected cases come from held-out [2024 public HMDA records](https://ffiec.cfpb.gov/data-browser/) for Philadelphia County, Pennsylvania. A class-weighted logistic regression trained on 6,299 applications reached 65.5% balanced accuracy on 1,558 others. Of 561 model denials, lenders approved 489. These are research model explanations, not the reasons for any lender's decision.

The score is 100 times the logit. Contributions use linear interventional SHAP against training means. Income is in thousands of US dollars, loan amount in US dollars, and combined loan-to-value in percent. The fourth input is a rank among 19 reported debt categories. The slider covers only exact percentages 36–49, where adjacent values correspond to adjacent ranks. The model's sensitivity depends on this encoding.

## Verification

Run `node tests/verify.cjs` from the repository root with Node.js. Tests compare scores, contributions and counterfactuals against the six research cases and check all 84 case and slider combinations. The site runs entirely in the browser. No survey records, private documents, analytics or user inputs are transmitted by the application.

## Files

- `docs/parameters.js` contains the training statistics, fitted coefficients and six public case profiles.
- `docs/model.js` computes the score and searches for the nearest decision change at least two points beyond zero.
- `docs/app.js` presents the explanations and controls.
- `tests/verify.cjs` checks numerical agreement with the audit.

GitHub Pages can serve the site from the **main** branch and **/docs** folder.
