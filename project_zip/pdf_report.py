
from io import BytesIO
from datetime import datetime

from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether
)


def generate_pdf(
    bug_report,
    analysis,
    filename=None
):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=24,
        leading=30,
        textColor=colors.HexColor("#263B63"),
        alignment=TA_CENTER,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=18,
        textColor=colors.HexColor("#263B63"),
        spaceBefore=12,
        spaceAfter=7
    ))

    styles.add(ParagraphStyle(
        name="ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        spaceAfter=5
    ))

    styles.add(ParagraphStyle(
        name="SmallText",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11,
        textColor=colors.grey
    ))

    story = []

    def add_paragraph(text, style="ReportBody"):

        # Escape user/AI text to prevent accidental
        # interpretation as ReportLab markup.
        safe_text = escape(str(text))

        # Replace unsupported characters for built-in fonts.
        safe_text = safe_text.encode(
            "latin-1", "replace"
        ).decode("latin-1")

        safe_text = safe_text.replace("\n", "<br/>")

        story.append(
            Paragraph(safe_text, styles[style])
        )

    def add_list(items):

        if not items:
            add_paragraph("No information provided.")
            return

        for index, item in enumerate(items, 1):
            add_paragraph(f"{index}. {item}")

    # HEADER

    add_paragraph("BUGLENS", "ReportTitle")

    add_paragraph(
        "AI-Powered Bug Analysis Report",
        "SmallText"
    )

    add_paragraph(
        f"Generated: {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
        "SmallText"
    )

    story.append(Spacer(1, 12))

    # BUG TITLE

    add_paragraph(analysis.title, "Heading1")

    # METADATA

    metadata = [
        ["CATEGORY", "SEVERITY", "PRIORITY", "CONFIDENCE"],
        [
            analysis.category,
            analysis.severity,
            analysis.priority,
            f"{analysis.confidence}/5"
        ]
    ]

    table = Table(
        metadata,
        colWidths=[42 * mm] * 4
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#263B63")),

        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        ("BACKGROUND", (0, 1), (-1, 1),
         colors.HexColor("#EAF0F8")),

        ("TEXTCOLOR", (0, 1), (-1, 1),
         colors.HexColor("#172033")),

        ("GRID", (0, 0), (-1, -1), 0.5,
         colors.HexColor("#D1D9E6")),

        ("ALIGN", (0, 0), (-1, -1), "CENTER"),

        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

        ("FONTSIZE", (0, 0), (-1, -1), 8),

        ("TOPPADDING", (0, 0), (-1, -1), 9),

        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))

    story.append(table)

    # SUMMARY

    story.append(Spacer(1, 12))

    add_paragraph("1. Bug Summary", "SectionHeading")
    add_paragraph(analysis.summary)

    # ORIGINAL REPORT

    add_paragraph("2. Original Bug Report", "SectionHeading")
    add_paragraph(bug_report)

    # ROOT CAUSES

    add_paragraph("3. Possible Root Causes", "SectionHeading")
    add_list(analysis.root_cause_hypotheses)

    # REPRODUCTION

    add_paragraph("4. Reproduction Steps", "SectionHeading")
    add_list(analysis.reproduction_steps)

    # DEBUGGING

    add_paragraph("5. Debugging Suggestions", "SectionHeading")
    add_list(analysis.debugging_suggestions)

    # MISSING INFORMATION

    add_paragraph("6. Missing Information", "SectionHeading")
    add_list(analysis.missing_information)

    # DISCLAIMER

    story.append(Spacer(1, 15))

    add_paragraph(
        "Disclaimer: This report contains AI-generated "
        "analysis. Root cause hypotheses and recommendations "
        "must be independently verified by a developer. "
        "The confidence score represents the AI's self-assessment "
        "and is not a statistically calibrated probability.",
        "SmallText"
    )

    def add_footer(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)

        canvas.drawString(
            18 * mm,
            10 * mm,
            "BugLens | AI Bug Analysis"
        )

        canvas.drawRightString(
            A4[0] - 18 * mm,
            10 * mm,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    buffer.seek(0)

    return buffer.getvalue()
