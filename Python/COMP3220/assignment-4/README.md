# COMP3220 Heart Disease Prediction

This project trains supervised models to predict the `HeartDisease` label in the COMP3220 heart-failure dataset and builds the Kaggle submission.

## Finish the submission

1. Install the dependencies:

   ```bash
   python3 -m pip install -r requirements.txt
   ```

2. Open `heart_failure_assignment.ipynb` in Jupyter, choose **Kernel → Restart & Run All**, then save. The run writes `predictions.csv` and the metric files the report reads.
3. Submit `predictions.csv` to the UWI Heart Failure competition on Kaggle. Save a screenshot of your leaderboard score as `kaggle_leaderboard.png` in this folder.
4. Build the report:

   ```bash
   python3 build_report.py
   ```

5. Build the zip for OurVLE:

   ```bash
   python3 package_submission.py
   ```

   The script warns you if the notebook has cells that did not run or the screenshot is missing.

## Files

| File | Job |
|------|-----|
| `heart_failure_assignment.ipynb` | data preparation, models, tuning and predictions |
| `build_report.py` | builds `report.docx` with the cover page, page border and section layout from the files the notebook writes |
| `cover_icon.png` | heart icon on the cover page |
| `package_submission.py` | zips the notebook, report and predictions |
| `data/` | training, competition and sample submission CSVs |
| `predictions.csv` | final predictions in Kaggle format |
| `baseline_metrics.csv`, `tuned_metrics.csv`, `grid_search_results.csv`, `confusion_matrices.csv` | results the report quotes |

The notebook finds the CSVs in a `data` folder or beside the notebook, so it runs if the marker places the files next to it.
