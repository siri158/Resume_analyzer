from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer


def _build_pdf_text(title: str, content: str, style_kind: str) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    if style_kind == "ats":
        title_style = ParagraphStyle("Title", parent=styles["Heading2"], alignment=0)
        body_style = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10)
    elif style_kind == "modern":
        title_style = ParagraphStyle("Title", parent=styles["Heading1"], alignment=0)
        body_style = ParagraphStyle("Body", parent=styles["Normal"], fontSize=11)
    else:  # minimal
        title_style = ParagraphStyle("Title", parent=styles["Heading3"], alignment=0)
        body_style = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10)

    story.append(Paragraph(title, title_style))
    story.append(Spacer(1, 8))

    # Split content into paragraphs by blank line
    for para in content.splitlines():
        if para.strip() == "":
            story.append(Spacer(1, 6))
            continue
        story.append(Paragraph(para.replace("\n", " "), body_style))
        story.append(Spacer(1, 4))

    doc.build(story)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf


def generate_resume_pdf(title: str, content: str, kind: str = "ats") -> bytes:
    """Generate a PDF bytes for the resume in given kind: ats, modern, minimal."""
    kind = (kind or "ats").lower()
    if kind not in {"ats", "modern", "minimal"}:
        kind = "ats"
    return _build_pdf_text(title, content, kind)
