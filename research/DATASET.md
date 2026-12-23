# Mortgage data and model

[Replication guide](../replication/README.md) · [Provenance and checksums](../replication/data/provenance.json) · [HMDA field definitions](https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields/)

## Cohort

The study used 2024 home-purchase records for Philadelphia County, Pennsylvania (42101). The public query returned 15,098 records with action codes 1, 2 or 3. Filters removed 6,984 applications outside the cohort. Another 257 lacked usable inputs. The remaining 7,857 records cover conventional first-lien loans on site-built, single-unit principal residences. The filters exclude reverse mortgages, open-end credit and business-purpose loans.

## Five fields in the public extract

| Column | Meaning |
| --- | --- |
| `income_thousand_usd` | Reported gross annual income in thousands of US dollars |
| `loan_amount_usd` | Loan amount in US dollars |
| `reported_cltv_percent` | Combined loan-to-value percentage |
| `debt_band_index` | Zero-based ordinal rank of the public debt-to-income category |
| `reported_approval` | 1 for originated or approved but unaccepted applications, 0 for lender denial |

The extract omits demographic fields, lender IDs and detailed geography. It contains no peer survey data.

## Model and cases

The script hashes each four-input profile to assign identical profiles to the same partition. It standardises predictors with training statistics and fits logistic regression with equal total weight for each class. The target is historical lender action. The model does not estimate repayment.

The score is 100 times the fitted logit, with approvals starting at zero. Exact interventional SHAP on the linear score decomposes the difference from the training reference. The audit checks these values by enumerating feature subsets. It chooses three held-out profiles on each side near absolute scores of 5, 16 and 27, among cases with a valid what-if change. Selection excludes lender outcomes. Six successful flips therefore cannot estimate how often arbitrary applications can flip.

The 19 ordered debt categories include three ranges below 36%, individual percentages from 36% through 49%, and two higher ranges. Each rank step changes the score by about 11.16 points, even though some ranks represent wider intervals. This sensitivity is specific to the encoding. The what-if search varies only exact percentages and requires a new score at least two points beyond the decision threshold.
