"""zip the notebook report and predictions for the ourvle submission"""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
NOTEBOOK = ROOT / "heart_failure_assignment.ipynb"
REPORT = ROOT / "report.docx"
PREDICTIONS = ROOT / "predictions.csv"
SCREENSHOT = ROOT / "kaggle_leaderboard.png"
ZIP_PATH = ROOT / "COMP3220_Assignment4_Submission.zip"


def notebook_problems() -> list[str]:
    """flag a notebook that was saved without a full run"""
    cells = json.loads(NOTEBOOK.read_text())["cells"]
    code_cells = [cell for cell in cells if cell["cell_type"] == "code"]
    problems = []
    if any(cell.get("execution_count") is None for cell in code_cells):
        problems.append("some notebook cells have not run, use Restart and Run All then save")
    if any(output.get("output_type") == "error" for cell in code_cells for output in cell.get("outputs", [])):
        problems.append("the notebook contains an error output")
    return problems


def main() -> int:
    missing = [path.name for path in (NOTEBOOK, REPORT, PREDICTIONS) if not path.exists()]
    if missing:
        print("missing:", ", ".join(missing))
        return 1

    problems = notebook_problems()
    # the report shows a placeholder until the screenshot file exists
    if not SCREENSHOT.exists():
        problems.append("kaggle_leaderboard.png is missing so the report still shows the placeholder")
    for problem in problems:
        print("warning:", problem)

    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in (NOTEBOOK, REPORT, PREDICTIONS):
            archive.write(path, path.name)
    print("saved:", ZIP_PATH.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
