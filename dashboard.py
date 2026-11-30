"""Academic Performance Dashboard - generates dashboard.png and dashboard.html.

Usage:  python dashboard.py
"""
import base64
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

from srms import analytics as an, config as cfg, viz


def load():
    df = pd.read_csv(cfg.CLEAN_CSV)
    summary = pd.read_csv(cfg.STUDENT_SUMMARY_CSV, index_col=0)
    return df, summary


def kpi_cards(m):
    return [
        ("Total Students", f"{m['total_students']}", viz.NAVY),
        ("Average Marks", f"{m['average_marks_pct']:.1f}%", viz.TEAL),
        ("Pass Rate", f"{m['overall_pass_rate']:.1f}%", viz.TEAL),
        ("Highest Scorer", f"{m['highest_scorer']}", viz.NAVY),
        ("Top Average", f"{m['highest_scorer_avg']:.1f}%", viz.NAVY),
        ("Avg Attendance", f"{m['average_attendance']:.1f}%", viz.TEAL),
        ("Below 75% Attendance", f"{m['below_75_attendance']}", viz.AMBER),
        ("Need Support", f"{m['needs_support']}", viz.RED),
    ]


def build_png(df, summary, path=None):
    m = an.headline_metrics(df, summary)
    fig = plt.figure(figsize=(22, 15), facecolor="#F4F6FA")
    gs = fig.add_gridspec(4, 12, height_ratios=[0.8, 3.3, 4.4, 2.3], hspace=0.3, wspace=1.4,
                          left=0.085, right=0.98, top=0.93, bottom=0.03)
    fig.text(0.085, 0.965, "Academic Performance Dashboard", fontsize=26, fontweight="bold", color=viz.NAVY)
    fig.text(0.085, 0.945, "Student Record and Academic Management System  |  "
             f"{m['total_students']} students, {m['total_records']} subject records, 4 semesters",
             fontsize=12, color=viz.GREY)

    # KPI cards ---------------------------------------------------------------
    cards = kpi_cards(m)
    kpi_gs = gs[0, :].subgridspec(1, 8, wspace=0.12)
    for i, (label, value, color) in enumerate(cards):
        ax = fig.add_subplot(kpi_gs[0, i])
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
        ax.add_patch(FancyBboxPatch((0.02, 0.05), 0.96, 0.9, boxstyle="round,pad=0.0,rounding_size=0.08",
                                    fc="white", ec="#DDE3EE", lw=1.2, transform=ax.transAxes))
        big = 20 if len(value) < 9 else 13
        ax.text(0.5, 0.56, value, ha="center", va="center", fontsize=big, fontweight="bold", color=color)
        ax.text(0.5, 0.2, label, ha="center", va="center", fontsize=9.5, color=viz.GREY)

    def panel(spec):
        ax = fig.add_subplot(spec)
        ax.set_facecolor("white")
        return ax

    viz.grade_count_plot(df, ax=panel(gs[1, 0:3]), save=False)
    viz.semester_line(df, ax=panel(gs[1, 3:6]), save=False)
    viz.attendance_hist(summary, ax=panel(gs[1, 6:9]), save=False)
    viz.top_students_bar(summary, n=8, ax=panel(gs[1, 9:12]), save=False)
    viz.subject_bar(df, ax=panel(gs[2, 0:5]), save=False)
    viz.attendance_vs_marks(summary, ax=panel(gs[2, 5:9]), save=False)
    viz.course_semester_heatmap(df, ax=panel(gs[2, 9:12]), save=False)

    ax = fig.add_subplot(gs[3, :])
    ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.03",
                                fc="white", ec="#DDE3EE", transform=ax.transAxes))
    ax.text(0.015, 0.9, "Academic Insights", fontsize=14, fontweight="bold", color=viz.NAVY)
    ins = an.build_insights(df, summary)
    for col, chunk in enumerate([ins[:4], ins[4:]]):
        y = 0.76
        for t in chunk:
            lines = textwrap.wrap(t, 88)
            ax.text(0.015 + col * 0.5, y, "\u2022 " + "\n   ".join(lines),
                    fontsize=9.5, va="top", color="#2B2F3A", linespacing=1.35)
            y -= 0.075 + 0.105 * len(lines) * 0.8
    path = path or (cfg.ROOT / "dashboard.png")
    fig.savefig(path, dpi=110, facecolor=fig.get_facecolor())
    plt.close(fig)
    return path


def _b64(name):
    return base64.b64encode((cfg.CHART_DIR / name).read_bytes()).decode()


def build_html(df, summary, path=None):
    m = an.headline_metrics(df, summary)
    tiles = "".join(f'<div class="tile"><div class="v" style="color:{c}">{v}</div><div class="l">{l}</div></div>'
                    for l, v, c in kpi_cards(m))
    charts = ["01_grade_distribution_count.png", "07_semester_trend_line.png", "04_attendance_histogram.png",
              "03_subject_average_bar.png", "05_attendance_vs_marks_scatter.png", "10_course_semester_heatmap.png",
              "06_top_students_bar.png", "09_subject_boxplot.png"]
    imgs = "".join(f'<figure><img src="data:image/png;base64,{_b64(c)}" alt="{c}"></figure>' for c in charts)
    top = summary.head(10).reset_index()
    top_rows = "".join(f"<tr><td>{r['rank']}</td><td>{r['student_id']}</td><td>{r['student_name']}</td><td>{r['course']}</td>"
                       f"<td>{r['avg_percentage']:.1f}</td><td>{r['cgpa']:.2f}</td><td>{r['attendance_pct']:.1f}</td></tr>"
                       for _, r in top.iterrows())
    sup = summary[summary["needs_support"]].sort_values("avg_percentage").reset_index()
    sup_rows = "".join(f"<tr><td>{r['student_id']}</td><td>{r['student_name']}</td><td>{r['course']}</td>"
                       f"<td>{r['avg_percentage']:.1f}</td><td>{r['attendance_pct']:.1f}</td><td>{r['failed_subjects']}</td>"
                       f"<td>{r['support_reason']}</td></tr>" for _, r in sup.iterrows())
    ins = "".join(f"<li>{t}</li>" for t in an.build_insights(df, summary))
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Academic Performance Dashboard</title>
<style>
:root{{--bg:#F4F6FA;--card:#fff;--ink:#1F3A5F;--mut:#6B7488;--line:#DDE3EE}}
@media (prefers-color-scheme: dark){{:root{{--bg:#12161F;--card:#1B2130;--ink:#E7ECF5;--mut:#9AA5BA;--line:#2B3347}}}}
body{{margin:0;font-family:Segoe UI,Arial,sans-serif;background:var(--bg);color:var(--ink)}}
header{{padding:24px 32px 8px}} h1{{margin:0;font-size:28px}} .sub{{color:var(--mut);margin-top:4px}}
.tiles{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;padding:16px 32px}}
.tile{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;text-align:center}}
.tile .v{{font-size:26px;font-weight:700}} .tile .l{{color:var(--mut);font-size:13px;margin-top:4px}}
section{{padding:8px 32px}} h2{{font-size:18px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(380px,1fr));gap:14px}}
figure{{margin:0;background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px}}
figure img{{width:100%;height:auto;display:block}}
ul.ins li{{margin:6px 0}} .card{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 20px}}
.wrap{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;font-size:14px}}
th,td{{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left}} th{{background:var(--bg)}}
footer{{padding:20px 32px;color:var(--mut);font-size:12px}}
</style></head><body>
<header><h1>Academic Performance Dashboard</h1>
<div class="sub">Student Record and Academic Management System &mdash; {m['total_students']} students, {m['total_records']} subject records, 4 semesters</div></header>
<div class="tiles">{tiles}</div>
<section><h2>Academic Insights</h2><div class="card"><ul class="ins">{ins}</ul></div></section>
<section><h2>Performance Charts</h2><div class="grid">{imgs}</div></section>
<section><h2>Top 10 Students</h2><div class="card wrap"><table><tr><th>Rank</th><th>ID</th><th>Name</th><th>Course</th><th>Avg %</th><th>CGPA</th><th>Attendance %</th></tr>{top_rows}</table></div></section>
<section><h2>Students Requiring Academic Support ({len(sup)})</h2><div class="card wrap"><table><tr><th>ID</th><th>Name</th><th>Course</th><th>Avg %</th><th>Attendance %</th><th>Failed subjects</th><th>Reason</th></tr>{sup_rows}</table></div></section>
<footer>Generated by dashboard.py from data/students_cleaned.csv</footer></body></html>"""
    path = path or (cfg.ROOT / "dashboard.html")
    path.write_text(html, encoding="utf-8")
    return path


if __name__ == "__main__":
    df, summary = load()
    print("PNG :", build_png(df, summary))
    print("HTML:", build_html(df, summary))
