"""Command-line front end for the Student Record and Academic Management System.

Run:  python main.py            -> interactive menu
      python main.py --report   -> print the academic summary report and exit
      python main.py --build    -> regenerate data, clean it, make charts + dashboard
"""
import argparse
import sys

import pandas as pd

from srms import analytics as an, config as cfg


def ensure_data():
    if not cfg.CLEAN_CSV.exists():
        build()


def build():
    from srms import data_generator, pipeline
    import dashboard
    data_generator.generate()
    _, clean, _, summary, _ = pipeline.run()
    dashboard.build_png(clean, summary)
    dashboard.build_html(clean, summary)
    print("Dataset generated, cleaned, analysed. Dashboard written to dashboard.png / dashboard.html")


def report():
    ensure_data()
    df = pd.read_csv(cfg.CLEAN_CSV)
    summary = pd.read_csv(cfg.STUDENT_SUMMARY_CSV, index_col=0)
    m = an.headline_metrics(df, summary)
    print("=" * 64)
    print(" ACADEMIC PERFORMANCE SUMMARY REPORT")
    print("=" * 64)
    print(f" Total students      : {m['total_students']}")
    print(f" Average marks       : {m['average_marks_pct']}%   Pass rate: {m['overall_pass_rate']}%")
    print(f" Highest scorer      : {m['highest_scorer']} ({m['highest_scorer_id']}) - {m['highest_scorer_avg']}%")
    print(f" Average attendance  : {m['average_attendance']}%   Below 75%: {m['below_75_attendance']} students")
    print(f" Best / weakest sem. : Semester {m['best_semester']} / Semester {m['weakest_semester']}")
    print(f" Best / weakest subj.: {m['best_subject']} / {m['weakest_subject']}")
    print(f" Need academic support: {m['needs_support']} students")
    print("\n Grade distribution:")
    print(an.grade_distribution(df).to_string(index=False))
    print("\n Insights:")
    for t in an.build_insights(df, summary):
        print("  -", t)


def student_card(summary, df, sid):
    sid = sid.strip().upper()
    if sid not in summary.index:
        print("  No student with that ID.")
        return
    r = summary.loc[sid]
    print(f"\n  {r['student_name']} ({sid})  |  {r['course']}  |  {r['gender']}")
    print(f"  Average {r['avg_percentage']}%  CGPA {r['cgpa']}  Attendance {r['attendance_pct']}%  "
          f"Rank {r['rank']}/{len(summary)}  Failed subjects {r['failed_subjects']}")
    print("  Needs support:", "YES - " + r["support_reason"] if r["needs_support"] else "No")
    sub = df[df["student_id"] == sid][["semester", "subject_name", "total_marks", "percentage", "grade", "attendance_pct"]]
    print(sub.to_string(index=False))


def menu():
    ensure_data()
    df = pd.read_csv(cfg.CLEAN_CSV)
    summary = pd.read_csv(cfg.STUDENT_SUMMARY_CSV, index_col=0)
    options = """
 ---------------- SRMS - Academic Analytics ----------------
  1. Summary report            5. Subject-wise performance
  2. Top-N students            6. Semester-wise performance
  3. Search student by name    7. Grade distribution
  4. Students needing support  8. Rebuild data + dashboard
  9. Open dashboard info       0. Exit
"""
    while True:
        print(options)
        c = input(" Choose an option: ").strip()
        if c == "1":
            report()
        elif c == "2":
            n = int(input(" N = ") or 10)
            print(summary.head(n)[["student_name", "course", "avg_percentage", "cgpa", "attendance_pct"]].to_string())
        elif c == "3":
            q = input(" Name contains: ").strip().lower()
            hits = summary[summary["student_name"].str.lower().str.contains(q)]
            print(hits[["student_name", "course", "avg_percentage", "attendance_pct"]].to_string() if len(hits) else "  No match.")
            if len(hits) == 1:
                student_card(summary, df, hits.index[0])
        elif c == "4":
            print(summary[summary["needs_support"]][["student_name", "avg_percentage", "attendance_pct", "support_reason"]].to_string())
        elif c == "5":
            print(an.subject_performance(df).to_string(index=False))
        elif c == "6":
            print(an.semester_performance(df).to_string(index=False))
        elif c == "7":
            print(an.grade_distribution(df).to_string(index=False))
        elif c == "8":
            build()
            df = pd.read_csv(cfg.CLEAN_CSV)
            summary = pd.read_csv(cfg.STUDENT_SUMMARY_CSV, index_col=0)
        elif c == "9":
            print("  Open dashboard.html in any browser, or view dashboard.png")
        elif c == "0":
            print(" Goodbye.")
            break
        else:
            print(" Invalid option.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--build", action="store_true")
    a = ap.parse_args()
    if a.build:
        build()
    elif a.report:
        report()
    else:
        try:
            menu()
        except (EOFError, KeyboardInterrupt):
            sys.exit(0)
