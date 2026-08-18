import os
import uuid
import secrets
from datetime import date, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from .. import models, schemas, auth_utils
from ..services import risk_engine

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

router = APIRouter(prefix="/reports", tags=["reports"])

REPORTS_DIR = os.path.join(os.getcwd(), "reports")
os.makedirs(REPORTS_DIR, exist_ok=True)

@router.get("", response_model=List[schemas.ReportResponse])
def get_reports(
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(models.Report).filter(models.Report.user_id == current_user.id).order_by(models.Report.generated_at.desc()).all()

@router.post("/generate", response_model=schemas.ReportResponse)
def generate_report(
    period_start: date,
    period_end: date,
    report_variant: str = "patient",
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    if period_start >= period_end:
        raise HTTPException(status_code=400, detail="Start date must be before end date")

    # Fetch User Profile
    profile = db.query(models.HealthProfile).filter(models.HealthProfile.user_id == current_user.id).first()
    age = profile.age if profile else "Not Set"
    avg_cycle = profile.average_cycle_length if profile else 28
    
    # Fetch cycle logs in range
    cycles = db.query(models.CycleLog).filter(
        models.CycleLog.user_id == current_user.id,
        models.CycleLog.start_date >= period_start,
        models.CycleLog.start_date <= period_end,
        models.CycleLog.soft_deleted_at == None
    ).order_by(models.CycleLog.start_date.asc()).all()

    # Fetch symptoms in range
    symptoms = db.query(models.SymptomLog).filter(
        models.SymptomLog.user_id == current_user.id,
        models.SymptomLog.log_date >= period_start,
        models.SymptomLog.log_date <= period_end,
        models.SymptomLog.soft_deleted_at == None
    ).order_by(models.SymptomLog.log_date.asc()).all()

    # Fetch lab results in range
    labs = db.query(models.LabResult).filter(
        models.LabResult.user_id == current_user.id,
        models.LabResult.test_date >= period_start,
        models.LabResult.test_date <= period_end
    ).order_by(models.LabResult.test_date.asc()).all()

    # Fetch medications in range
    medications = db.query(models.MedicationLog).filter(
        models.MedicationLog.user_id == current_user.id,
        models.MedicationLog.start_date <= period_end
    ).order_by(models.MedicationLog.start_date.asc()).all()

    # Fetch latest risk assessment
    risks = risk_engine.evaluate_risks(current_user.id, db)

    # File setup
    report_id = str(uuid.uuid4())
    filename = f"report_{report_id}.pdf"
    filepath = os.path.join(REPORTS_DIR, filename)

    # RENDER PDF using ReportLab
    doc = SimpleDocTemplate(filepath, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Styling settings based on variant
    is_clinical = report_variant == "clinical"
    primary_color = colors.HexColor('#000000') if is_clinical else colors.HexColor('#5B4A8A')
    bg_color = colors.white if is_clinical else colors.HexColor('#FAF7F4')
    header_text_color = colors.HexColor('#000000') if is_clinical else colors.white

    # Title
    title_style = ParagraphStyle(
        'ReportTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        textColor=primary_color,
        spaceAfter=15
    )
    story.append(Paragraph("HERBUDDY Health & Wellness Report", title_style))
    story.append(Paragraph(f"Generated on: {date.today().strftime('%B %d, %Y')}", styles['Normal']))
    story.append(Paragraph(f"Reporting Interval: {period_start.strftime('%m/%d/%Y')} to {period_end.strftime('%m/%d/%Y')}", styles['Normal']))
    story.append(Paragraph(f"Report Type: {report_variant.capitalize()} Format", styles['Normal']))
    story.append(Spacer(1, 15))

    # User Profile Section
    story.append(Paragraph("<b>1. Patient Profile Summary</b>", styles['Heading2']))
    profile_data = [
        ["Patient Email", current_user.email],
        ["Patient Age", str(age)],
        ["Average Cycle Length", f"{avg_cycle} days"]
    ]
    t_profile = Table(profile_data, colWidths=[150, 350])
    t_profile.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg_color),
        ('PADDING', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E7E0D9')),
    ]))
    story.append(t_profile)
    story.append(Spacer(1, 15))

    # Cycle Logging History Section
    story.append(Paragraph("<b>2. Menstrual Cycle History</b>", styles['Heading2']))
    if cycles:
        cycle_table_data = [["Start Date", "End Date", "Flow Intensity", "Notes"]]
        for c in cycles:
            cycle_table_data.append([
                c.start_date.strftime('%m/%d/%Y'),
                c.end_date.strftime('%m/%d/%Y') if c.end_date else "Ongoing",
                c.flow_intensity.capitalize() if c.flow_intensity else "N/A",
                c.notes or ""
            ])
        t_cycles = Table(cycle_table_data, colWidths=[100, 100, 100, 200])
        t_cycles.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), primary_color),
            ('TEXTCOLOR', (0,0), (-1,0), header_text_color),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E7E0D9')),
            ('PADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(t_cycles)
    else:
        story.append(Paragraph("No cycles logged during this period.", styles['Normal']))
    story.append(Spacer(1, 15))

    # Symptom Logging History Section
    story.append(Paragraph("<b>3. Logged Health Symptoms</b>", styles['Heading2']))
    if symptoms:
        symptom_table_data = [["Date", "Symptom", "Severity", "Phase", "Notes"]]
        for s in symptoms:
            severity_str = "Mild" if s.severity == 1 else "Moderate" if s.severity == 2 else "Severe"
            symptom_table_data.append([
                s.log_date.strftime('%m/%d/%Y'),
                s.symptom_type.label,
                severity_str,
                s.cycle_phase.capitalize() if s.cycle_phase else "N/A",
                s.notes or ""
            ])
        t_syms = Table(symptom_table_data, colWidths=[80, 100, 80, 80, 160])
        t_syms.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), primary_color),
            ('TEXTCOLOR', (0,0), (-1,0), header_text_color),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E7E0D9')),
            ('PADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(t_syms)
    else:
        story.append(Paragraph("No symptoms logged during this period.", styles['Normal']))
    story.append(Spacer(1, 15))

    # Risk Assessment Section
    story.append(Paragraph("<b>4. Uterine & Reproductive Health Risk Assessment</b>", styles['Heading2']))
    story.append(Paragraph("<i>Note: This is an analytical screening report to support medical discussion. It is not a clinical diagnosis.</i>", styles['Italic']))
    story.append(Spacer(1, 5))

    risk_table_data = [["Condition", "Assessed Risk Band", "Primary Contributing Factors"]]
    for r in risks:
        factors_text = "\n".join([f"- {f['factor']}" for f in r["contributing_factors"]])
        risk_table_data.append([
            r["condition_type"].replace("_", " ").title(),
            r["risk_band"].upper(),
            factors_text
        ])
    t_risks = Table(risk_table_data, colWidths=[120, 120, 260])
    t_risks.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), primary_color),
        ('TEXTCOLOR', (0,0), (-1,0), header_text_color),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E7E0D9')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_risks)
    story.append(Spacer(1, 15))

    # Optional Lab Results (Clinical additions)
    if is_clinical:
        story.append(Paragraph("<b>5. Logged Lab Results</b>", styles['Heading2']))
        if labs:
            lab_table_data = [["Date", "Test", "Value", "Reference Range"]]
            for l in labs:
                lab_table_data.append([
                    l.test_date.strftime('%m/%d/%Y'),
                    l.test_type.upper(),
                    f"{l.value} {l.unit}",
                    l.reference_range or "N/A"
                ])
            t_labs = Table(lab_table_data, colWidths=[100, 150, 120, 130])
            t_labs.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), primary_color),
                ('TEXTCOLOR', (0,0), (-1,0), header_text_color),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E7E0D9')),
                ('PADDING', (0,0), (-1,-1), 6),
            ]))
            story.append(t_labs)
        else:
            story.append(Paragraph("No laboratory test values logged in this interval.", styles['Normal']))
        story.append(Spacer(1, 15))

        # Optional Medication Tracking
        story.append(Paragraph("<b>6. Medication & Supplement Logs</b>", styles['Heading2']))
        if medications:
            med_table_data = [["Name", "Dosage", "Frequency", "Start Date"]]
            for m in medications:
                med_table_data.append([
                    m.name,
                    m.dosage or "N/A",
                    m.frequency or "N/A",
                    m.start_date.strftime('%m/%d/%Y')
                ])
            t_meds = Table(med_table_data, colWidths=[150, 100, 130, 120])
            t_meds.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), primary_color),
                ('TEXTCOLOR', (0,0), (-1,0), header_text_color),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E7E0D9')),
                ('PADDING', (0,0), (-1,-1), 6),
            ]))
            story.append(t_meds)
        else:
            story.append(Paragraph("No medication logs recorded.", styles['Normal']))
        story.append(Spacer(1, 20))

        # Technical methodology footnotes
        story.append(Paragraph("<b>Methodology & Footnotes:</b>", styles['Heading3']))
        story.append(Paragraph("Assessments compiled using HERBUDDY Ruleset version: <i>herbuddy-rules-v1.0</i>. For full clinical parameters and rule sets, visit <u>herbuddy.com/clinical-rules</u>.", styles['Italic']))

    doc.build(story)

    # Save metadata in DB — generate a share_token for unauthenticated download
    share_token = secrets.token_urlsafe(32)
    db_report = models.Report(
        user_id=current_user.id,
        period_start=period_start,
        period_end=period_end,
        report_variant=report_variant,
        file_url=filepath,
        share_token=share_token
    )
    db.add(db_report)
    db.commit()
    db.refresh(db_report)

    return db_report

@router.get("/{report_id}/download")
def download_report(
    report_id: str,
    token: Optional[str] = Query(None, description="Share token for unauthenticated download"),
    db: Session = Depends(get_db),
    current_user: Optional[models.User] = Depends(auth_utils.get_optional_user)
):
    # Allow access via share_token OR authenticated user
    if token:
        report = db.query(models.Report).filter(
            models.Report.id == report_id,
            models.Report.share_token == token
        ).first()
        if not report:
            raise HTTPException(status_code=403, detail="Invalid or expired share token")
    elif current_user:
        report = db.query(models.Report).filter(
            models.Report.id == report_id,
            models.Report.user_id == current_user.id
        ).first()
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
    else:
        raise HTTPException(status_code=401, detail="Authentication required")

    if not os.path.exists(report.file_url):
        raise HTTPException(status_code=404, detail="PDF file not found on disk")

    return FileResponse(
        path=report.file_url,
        media_type="application/pdf",
        filename=f"Herbuddy_Report_{report.period_start}_to_{report.period_end}.pdf"
    )
