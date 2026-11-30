# Student Record and Academic Management System - Academic Performance Analytics Dashboard

Turns student records (marks + attendance) into cleaned data, NumPy/Pandas analysis, 15 charts and a dashboard.
100 students, 4 semesters, 20 subjects, 1,995 cleaned records. (Dataset is synthetic; the schema works with real exports.)

## Quick start
```bash
pip install -r requirements.txt
python main.py --build      # generate data -> clean -> analyse -> charts -> dashboard
python main.py --report     # text summary
python main.py              # interactive menu
python -m unittest discover -s tests -v   # 18 tests
```
Open `dashboard.html` in a browser, or view `dashboard.png`.

## Structure
| Path | Contents |
|---|---|
| `srms/` | package: record system, cleaning, analytics (NumPy + Pandas), charts, flowcharts, pipeline |
| `data/` | `students_raw.csv`, `students_cleaned.csv`, `student_summary.csv`, `ground_truth_clean.csv` |
| `notebooks/` | 01 NumPy, 02 Pandas, 03 EDA + visualisation (outputs included) |
| `charts/`, `flowcharts/` | 15 charts, 6 flowcharts |
| `reports/` | summary CSVs, `cleaning_log.csv`, `results.json` |
| `docs/` | Technical Documentation, Data Cleaning, EDA, Visualization reports, User Manual |
| `tests/` | unit tests |
| `tools/` | builders for notebooks, facts, Word reports, presentation |

## Headline results
Average 66.5% | pass rate 96.0% | top scorer Kavya Patil (89.5%) | 21 students need support |
best semester 3 | weakest subject Engineering Mathematics II | attendance-marks correlation r = 0.54.

## Using your own data
Put a CSV with the 12 columns described in `docs/User_Manual.docx` at `data/students_raw.csv`, then run
`python -m srms.pipeline` and `python dashboard.py`.
