"""Compare a fresh model run and the survey tables with the public results."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE = Path(__file__).resolve().parent


def check(actual, expected, path="audit"):
    if isinstance(expected, dict):
        for key, value in expected.items():
            check(actual[key], value, f"{path}.{key}")
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            raise ValueError(path)
        for i, value in enumerate(expected):
            check(actual[i], value, f"{path}[{i}]")
    elif isinstance(expected, float):
        np.testing.assert_allclose(actual, expected, rtol=1e-8, atol=1e-8, err_msg=path)
    elif actual != expected:
        raise ValueError(f"{path}: {actual} differs from {expected}")


def main():
    with TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, "-X", "utf8", str(HERE / "run_hmda_audit.py"),
                        "--output", tmp], check=True, stdout=subprocess.DEVNULL)
        audit = json.loads((Path(tmp) / "HMDA_Audit_Results.json").read_text(encoding="utf-8"))
        audit["cases"] = audit["hmda_cases"]
        check(audit, json.loads((HERE / "expected.json").read_text(encoding="utf-8")))
    print("HMDA model, metrics, six cases, allocations and secondary contrasts passed.")
    result = subprocess.check_output([sys.executable, "-X", "utf8", str(HERE / "analyse_survey.py")],
                                     encoding="utf-8")
    expected = (HERE.parent / "evaluation" / "results.md").read_text(encoding="utf-8")
    if result.splitlines() != expected.splitlines():
        raise ValueError("Survey table mismatch")
    print("All survey tables and paired intervals passed.")


if __name__ == "__main__":
    main()
