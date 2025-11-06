from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

def generate_fir_pdf(fir):
    """Generates a PDF for a given FIR object using ReportLab."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=72, leftMargin=72,
                            topMargin=72, bottomMargin=18)
    
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    story.append(Paragraph("First Information Report (FIR)", styles['h1']))
    story.append(Spacer(1, 0.25 * inch))
    
    # FIR Details
    story.append(Paragraph(f"<b>FIR ID:</b> {fir.fir_id_str}", styles['BodyText']))
    story.append(Paragraph(f"<b>Date Filed:</b> {fir.created_at.strftime('%Y-%m-%d %H:%M')}", styles['BodyText']))
    story.append(Paragraph(f"<b>Status:</b> {fir.status}", styles['BodyText']))
    story.append(Paragraph(f"<b>Complainant:</b> {fir.complainant_name}", styles['BodyText']))
    story.append(Paragraph(f"<b>Incident Date:</b> {fir.incident_date.strftime('%Y-%m-%d')}", styles['BodyText']))
    story.append(Spacer(1, 0.25 * inch))

    # Incident Details
    story.append(Paragraph("Incident Details", styles['h3']))
    story.append(Paragraph(fir.incident_details.replace('\n', '<br/>'), styles['BodyText']))
    story.append(Spacer(1, 0.25 * inch))
    
    # AI Summary
    if fir.generated_summary:
        story.append(Paragraph("AI Generated Summary", styles['h3']))
        story.append(Paragraph(fir.generated_summary.replace('\n', '<br/>'), styles['BodyText']))
        story.append(Spacer(1, 0.25 * inch))
        
    # Suggested Sections
    if fir.suggested_sections:
        story.append(Paragraph("Suggested Legal Sections", styles['h3']))
        story.append(Paragraph(fir.suggested_sections, styles['BodyText']))
        story.append(Spacer(1, 0.25 * inch))

    doc.build(story)
    buffer.seek(0)
    return buffer