
import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.core.schemas.report import InterviewReport

SCORE_ROWS = [
    ("Overall", "overall_score"),
    ("Technical", "technical_score"),
    ("Behavioral", "behavioral_score"),
    ("Grammar & communication", "grammar_communication_score"),
    
]


def build_report_pdf(report: InterviewReport) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        title=f"Interview Report - {report.role} @ {report.company}",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleX", parent=styles["Title"], fontSize=20, spaceAfter=4)
    heading_style = ParagraphStyle("HeadingX", parent=styles["Heading2"], spaceBefore=16, spaceAfter=8)
    meta_style = ParagraphStyle("Meta", parent=styles["Normal"], textColor=colors.grey, spaceAfter=12)
    body_style = styles["Normal"]

    story = []

    name_line = f"{report.candidate_name} — " if report.candidate_name else ""
    story.append(Paragraph(f"{name_line}{report.role} @ {report.company}", title_style))
    story.append(
        Paragraph(
            f"{report.interview_round.replace('_', ' ').title()} &middot; "
            f"{report.total_questions} questions &middot; "
            f"generated {report.generated_at:%Y-%m-%d %H:%M} UTC",
            meta_style,
        )
    )

    story.append(Paragraph("Score Breakdown", heading_style))
    rows = [[label, f"{getattr(report.scores, field):.1f} / 10"] for label, field in SCORE_ROWS]
    table = Table(rows, colWidths=[9 * cm, 4 * cm])
    table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("LINEBELOW", (0, 0), (-1, -2), 0.5, colors.HexColor("#dddddd")),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(table)

    def bullet_section(title: str, items: list[str]) -> None:
        if not items:
            return
        story.append(Paragraph(title, heading_style))
        story.append(
            ListFlowable(
                [ListItem(Paragraph(item, body_style)) for item in items],
                bulletType="bullet",
                leftIndent=14,
            )
        )

    bullet_section("Strengths", report.strengths)
    bullet_section("Weaknesses", report.weaknesses)
    bullet_section("Areas of Improvement", report.areas_of_improvement)

    if report.per_question_summary:
        story.append(Paragraph("Per-question Summary", heading_style))
        for i, q in enumerate(report.per_question_summary, start=1):
            story.append(
                Paragraph(f"<b>Q{i}. ({q.get('category', '')})</b> {q.get('question', '')}", body_style)
            )
            story.append(
                Paragraph(f"Score: {q.get('score', '—')} — {q.get('one_line_feedback', '')}", meta_style)
            )
            story.append(Spacer(1, 6))

    doc.build(story)
    return buffer.getvalue()
