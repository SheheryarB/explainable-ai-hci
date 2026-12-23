# Reproduce the research

The two analyses have distinct inputs. The mortgage audit uses five fields from public HMDA application records. The peer survey analysis uses [grouped counts](../evaluation/aggregate_results.json). Neither script needs the private Google Forms export.

## Quick verification

Start in the repository root. These commands use Python 3.12 and NumPy 2.3.5. After installing NumPy, verification works offline.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r replication/requirements.txt
.\.venv\Scripts\python.exe replication/verify.py
```

**macOS or Linux**

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r replication/requirements.txt
.venv/bin/python replication/verify.py
```

[verify.py](verify.py) fits the model in a temporary directory. It compares the test results, weights, selected case scores, signed contributions, alternative debt ratios, scheduled allocations and secondary contrasts with [expected.json](expected.json). It also checks the generated survey tables against [results.md](../evaluation/results.md). The floating-point tolerance is 1e−8 for absolute and relative differences. Keep Python assertions enabled.

## Run each analysis

Use the same environment’s Python executable in place of `python` below.

```sh
python replication/run_hmda_audit.py
python -X utf8 replication/analyse_survey.py
```

- [Mortgage audit](run_hmda_audit.py) reads the bundled [extract](data/hmda.csv) and [provenance](data/provenance.json). It writes a JSON audit, HTML explanation cards and allocation key into the ignored `replication/output/` directory. Cards and schedules are for the **proposed** experiment. [Study helpers](study_helpers.py) also compute two contrasts from published aggregate results in [Kuhl et al., section 4.2](https://arxiv.org/html/2306.07637#S4.SS2).
- [Survey analysis](analyse_survey.py) prints Markdown tables. See the [scoring rules](../evaluation/survey_methodology.md) for how the paired bootstrap uses frequencies without reconstructing individual submissions.
- The simulator has an independent check. With Node.js installed, run `node tests/verify.cjs` from the root.

## Expected results

| Check | Expected |
| --- | --- |
| Training / held out | 6,299 / 1,558 |
| Accuracy / balanced accuracy / ROC AUC | 66.1% / 65.5% / 0.713 |
| Six selected cases | 24 matched chart and prose values, 6 label flips |
| C01 at 41% and 42% debt-to-income | +4.9 and −6.3 points |
| Clear ratings for chart / prose / what-if | 32 / 41 / 30 out of 73 |
| Prose minus chart, share clear | +12.3 percentage points, 95% interval +1.4 to +23.3 |

## Rebuild from the original public data

The [dataset notes](../research/DATASET.md) describe the source, variables and filters. Optionally download the [HMDA Data Browser CSV](https://ffiec.cfpb.gov/v2/data-browser-api/view/csv?years=2024&counties=42101&actions_taken=1,2,3&loan_purposes=1) and save it as `hmda_source.csv` in the root. Leave the raw download out of Git.

```sh
python replication/run_hmda_audit.py --raw hmda_source.csv --output replication/output/regenerated
```

Compare the resulting provenance file with the bundled one. The upstream dataset may change. The bundled extract preserves the original analysis. The script checks its SHA-256 checksum before fitting. Git preserves that file’s original line endings.
