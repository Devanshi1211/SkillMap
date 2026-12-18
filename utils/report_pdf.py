"""Professional PDF report generator for SkillMap Multi-Department Final Student Report."""

from __future__ import annotations

from datetime import datetime
from io import BytesIO
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.graphics.shapes import Circle, Drawing, Line, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

PINK_PRIMARY = colors.HexColor("#632C43")
PINK_DEEP = colors.HexColor("#7B3854")
PINK_SOFT = colors.HexColor("#E8B9C6")
PINK_LIGHT = colors.HexColor("#FCF9F8")
TEXT_DARK = colors.HexColor("#35242B")
TEXT_MUTED = colors.HexColor("#806D73")
BORDER_PINK = colors.HexColor("#EBDDE1")


def _build_skillmap_logo_drawing() -> Drawing:
    d = Drawing(220, 44)
    d.add(Rect(0, 4, 36, 36, rx=8, ry=8, fillColor=PINK_PRIMARY, strokeColor=PINK_PRIMARY))
    for x_pos, top_y in [(9, 20), (15, 30), (21, 25), (27, 33)]:
        d.add(Line(x_pos, 11, x_pos, top_y, strokeColor=colors.white, strokeWidth=2.5))
    d.add(Circle(27, 33, 2.2, fillColor=PINK_SOFT, strokeColor=PINK_SOFT))
    d.add(String(45, 23, "SkillMap", fontName="Helvetica-Bold", fontSize=18, fillColor=TEXT_DARK))
    d.add(String(45, 9, "Student Career Intelligence", fontName="Helvetica", fontSize=9.5, fillColor=PINK_PRIMARY))
    return d


def _render_subject_chart_png(skill_scores: list[dict[str, Any]], track_label: str) -> BytesIO:
    ordered = sorted(skill_scores, key=lambda s: (s["percentage"], s["skill"]))
    labels = [s["skill"] for s in ordered]
    values = [float(s["percentage"]) for s in ordered]
    bar_colors = ["#BE185D" if v >= 70 else ("#DB2777" if v >= 50 else "#F472B6") for v in values]

    fig, ax = plt.subplots(figsize=(6.4, 3.0), dpi=160)
    bars = ax.barh(labels, values, color=bar_colors, height=0.62)
    ax.set_xlim(0, 114)
    ax.set_xlabel("Score (%)", fontsize=9, color="#374151")
    ax.set_title(f"Subject Performance — {track_label}", fontsize=10.5, fontweight="bold", color="#BE185D", loc="left")
    ax.grid(axis="x", linestyle="--", alpha=0.45, color="#FBCFE8")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bar, val in zip(bars, values):
        ax.text(val + 2, bar.get_y() + bar.get_height() / 2, f"{val:.0f}%", va="center", fontsize=8.5, color="#374151")
    plt.tight_layout()
    buf = BytesIO()
    fig.savefig(buf, format="png", facecolor="#FFFFFF")
    plt.close(fig)
    buf.seek(0)
    return buf


def generate_student_report_pdf(
    *,
    student: dict[str, Any],
    track_label: str,
    assessment: dict[str, Any] | None,
    manual_skills: list[dict[str, Any]],
    projects: list[dict[str, Any]],
    certificates: list[dict[str, Any]],
    career_recs: list[dict[str, Any]],
    gap_data: dict[str, Any] | None,
    indian_jobs: list[dict[str, Any]],
    saved_jobs: list[dict[str, Any]],
) -> bytes:
    """Compile a clean multi-department Student Career Assessment Report PDF."""
    buf = BytesIO()
    report_date = datetime.now().strftime("%d %b %Y, %I:%M %p")

    def _draw_footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(TEXT_MUTED)
        canvas.drawString(18 * mm, 12 * mm, f"SkillMap • Student Career Assessment Report • Generated {report_date}")
        canvas.drawRightString(A4[0] - 18 * mm, 12 * mm, f"Page {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm,
        title=f"SkillMap Report - {student['full_name']}",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleP", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=20, leading=25, textColor=PINK_DEEP, alignment=0, spaceAfter=5)
    sub_style = ParagraphStyle("SubP", parent=styles["Normal"], fontName="Helvetica", fontSize=10.5, leading=14, textColor=TEXT_DARK, spaceAfter=12)
    h2_style = ParagraphStyle("H2P", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12.5, leading=16, textColor=PINK_DEEP, spaceBefore=10, spaceAfter=5)
    body_style = ParagraphStyle("BodyP", parent=styles["Normal"], fontName="Helvetica", fontSize=9.2, leading=13, textColor=TEXT_DARK, spaceAfter=4)
    small_style = ParagraphStyle("SmallP", parent=styles["Normal"], fontName="Helvetica", fontSize=8.2, leading=11.5, textColor=TEXT_MUTED, spaceAfter=3)

    story: list[Any] = []
    story.append(_build_skillmap_logo_drawing())
    story.append(Spacer(1, 10))
    story.append(Paragraph("STUDENT CAREER ASSESSMENT REPORT", title_style))
    story.append(Paragraph(f"Academic Profile, Department Assessment, Skill Gaps & Indian Job Readiness ({track_label})", sub_style))

    cgpa_str = f"{student['cgpa']:.2f}" if student.get("cgpa") is not None else "Not Available"
    city_str = (student.get("city") or "").strip() or "Not Specified"
    dept_str = (student.get("department") or "").strip() or track_label
    assess_str = f"{assessment['total_score']}/{assessment['total_questions']} ({assessment['percentage']}%)" if assessment else "Not Completed"

    prof_rows = [
        ["Student Name", student["full_name"], "Email", student["email"]],
        ["College", student["college_name"], "Degree & Branch", f"{student['degree']} ({student['branch']})"],
        ["Department", dept_str, "Semester / Year", f"Sem {student['current_semester']} / {student['graduation_year']}"],
        ["CGPA", cgpa_str, "Preferred City", city_str],
        ["Assessment Score", assess_str, "Best Career Match", career_recs[0]["role"] if career_recs else "Not Available"],
    ]
    ptbl = Table(prof_rows, colWidths=[32 * mm, 55 * mm, 33 * mm, 54 * mm])
    ptbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), PINK_SOFT),
                ("BACKGROUND", (2, 0), (2, -1), PINK_SOFT),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.4),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER_PINK),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(ptbl)
    story.append(Spacer(1, 10))

    # 1. Assessment Performance
    story.append(Paragraph("01. Assessment Performance & Subject Strengths", h2_style))
    if not assessment:
        story.append(Paragraph("Skill assessment has not been completed yet.", body_style))
    else:
        s_rows = [["Subject / Skill", "Correct / Total", "Score (%)", "Status"]]
        for s in sorted(assessment["skill_scores"], key=lambda x: (-x["percentage"], x["skill"])):
            lbl = "Strong" if s["percentage"] >= 70 else ("Basic" if s["percentage"] >= 50 else "Needs Improvement")
            s_rows.append([s["skill"], f"{s['correct']} / {s['total']}", f"{s['percentage']}%", lbl])
        stbl = Table(s_rows, colWidths=[58 * mm, 36 * mm, 34 * mm, 46 * mm])
        stbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), PINK_PRIMARY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.3),
                    ("GRID", (0, 0), (-1, -1), 0.5, BORDER_PINK),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PINK_LIGHT]),
                ]
            )
        )
        story.append(stbl)
        story.append(Spacer(1, 8))
        story.append(Image(_render_subject_chart_png(assessment["skill_scores"], track_label), width=168 * mm, height=76 * mm))

    story.append(PageBreak())

    # 2. Skills, Projects & Certificates
    story.append(Paragraph("02. Added Skills, Projects & Certificates", h2_style))
    if manual_skills:
        sk_txt = ", ".join(f"{s['skill_name']} ({s['skill_type']})" for s in manual_skills)
        story.append(Paragraph(f"<b>Added Skills:</b> {sk_txt}", body_style))
    else:
        story.append(Paragraph("<b>Added Skills:</b> None added manually.", body_style))

    if projects:
        p_rows = [["Project Title", "Tools / Technologies", "Description"]]
        for p in projects:
            p_rows.append([Paragraph(p["title"], body_style), Paragraph(p.get("technologies") or "N/A", small_style), Paragraph(p["description"], small_style)])
        pr_tbl = Table(p_rows, colWidths=[45 * mm, 42 * mm, 87 * mm])
        pr_tbl.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), PINK_SOFT), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("GRID", (0, 0), (-1, -1), 0.5, BORDER_PINK), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
        story.append(pr_tbl)
    else:
        story.append(Paragraph("<b>Projects:</b> None added yet.", body_style))

    story.append(Spacer(1, 6))
    if certificates:
        c_rows = [["Certificate", "Organization", "Date / Link"]]
        for c in certificates:
            meta = " • ".join(x for x in [c.get("issue_date"), c.get("certificate_link")] if x) or "Verified"
            c_rows.append([Paragraph(c["certificate_name"], body_style), Paragraph(c["issuing_organization"], small_style), Paragraph(meta, small_style)])
        cr_tbl = Table(c_rows, colWidths=[64 * mm, 50 * mm, 60 * mm])
        cr_tbl.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), PINK_SOFT), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("GRID", (0, 0), (-1, -1), 0.5, BORDER_PINK), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
        story.append(cr_tbl)
    else:
        story.append(Paragraph("<b>Certificates:</b> None added yet.", body_style))

    # 3. Career Recommendations & Skill Gap
    story.append(Paragraph("03. Career Recommendations & Skill Gap Roadmap", h2_style))
    if career_recs:
        car_rows = [["Career Role", "Suitability", "Why It Suits You"]]
        for r in career_recs[:5]:
            car_rows.append([Paragraph(r["role"], body_style), f"{r['suitability_pct']}%", Paragraph(r["why_suits"], small_style)])
        ctbl = Table(car_rows, colWidths=[48 * mm, 24 * mm, 102 * mm])
        ctbl.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), PINK_PRIMARY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("GRID", (0, 0), (-1, -1), 0.5, BORDER_PINK), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
        story.append(ctbl)

    if gap_data:
        story.append(Spacer(1, 8))
        story.append(Paragraph(f"<b>Skill Gap Summary for {gap_data['role']}:</b>", body_style))
        g_rows = [["Required Skill", "Student Level", "Recommendation"]]
        for gr in gap_data["comparison_rows"]:
            g_rows.append([Paragraph(gr["Required Skill"], body_style), Paragraph(gr["Student Level"], small_style), Paragraph(gr["Recommendation"], small_style)])
        gtbl = Table(g_rows, colWidths=[45 * mm, 42 * mm, 87 * mm])
        gtbl.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), PINK_SOFT), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("GRID", (0, 0), (-1, -1), 0.5, BORDER_PINK), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
        story.append(gtbl)

    # 4. Indian Job Opportunities
    story.append(Paragraph("04. Indian Job & Internship Readiness", h2_style))
    if indian_jobs:
        j_rows = [["Job Role", "Company", "Location", "Match"]]
        for j in indian_jobs[:6]:
            match_txt = f"{j['match_pct']}%" if j.get("match_pct") is not None else "—"
            j_rows.append([
                Paragraph(j.get("title", ""), body_style),
                Paragraph(j.get("company_name", ""), small_style),
                Paragraph(j.get("location", ""), small_style),
                match_txt,
            ])
        jtbl = Table(j_rows, colWidths=[64 * mm, 44 * mm, 46 * mm, 20 * mm])
        jtbl.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), PINK_SOFT), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("GRID", (0, 0), (-1, -1), 0.5, BORDER_PINK)]))
        story.append(jtbl)
    else:
        story.append(Paragraph("Check Indian job portals (NCS, AICTE, Internshala, LinkedIn India) inside Jobs & Internships.", body_style))
    story.append(Paragraph(f"Saved Applications Tracked: {len(saved_jobs)}", small_style))

    doc.build(story, onFirstPage=_draw_footer, onLaterPages=_draw_footer)
    return buf.getvalue()
