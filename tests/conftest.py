"""Pytest plugin hooks to export PASS/FAIL results to reports/test_results.csv."""

from pathlib import Path
import pandas as pd
import pytest

_RESULTS: list[dict] = []


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Capture outcome of each test call phase."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call":
        _RESULTS.append(
            {
                "test_id": f"TC-{len(_RESULTS) + 1:02d}",
                "test_case": item.name,
                "status": "PASS" if report.passed else "FAIL",
                "duration_sec": round(float(report.duration), 4),
                "details": "Passed" if report.passed else str(report.longrepr).splitlines()[-1],
            }
        )


def pytest_sessionfinish(session, exitstatus):
    """Write test summary CSV to reports/test_results.csv after suite finishes."""
    if not _RESULTS:
        return
    out_path = Path(__file__).resolve().parent.parent / "reports" / "test_results.csv"
    try:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(_RESULTS).to_csv(out_path, index=False)
    except PermissionError:
        pass
