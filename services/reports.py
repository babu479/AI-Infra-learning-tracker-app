from pathlib import Path
import pandas as pd
from sqlalchemy.orm import Session
from database.models import Week, Topic, AssessmentAttempt, StudySession


def weekly_report(db: Session) -> pd.DataFrame:
    rows = []
    for week in db.query(Week).order_by(Week.number):
        topics = db.query(Topic).filter(Topic.week_id == week.id).all()
        hours = sum(session.hours for session in db.query(StudySession).filter(StudySession.week_id == week.id))
        rows.append({"week": week.number, "title": week.title, "status": week.status,
                     "topics_completed": sum(topic.completed for topic in topics),
                     "topics_total": len(topics), "study_hours": round(hours, 1)})
    return pd.DataFrame(rows)


def assessment_report(db: Session) -> pd.DataFrame:
    rows = []
    for attempt in db.query(AssessmentAttempt).order_by(AssessmentAttempt.created_at):
        rows.append({"attempt_id": attempt.id, "assessment": attempt.assessment.title,
                     "score": attempt.score, "passed": attempt.passed,
                     "attempted_at": attempt.created_at.isoformat()})
    return pd.DataFrame(rows)


def topic_report(db: Session) -> pd.DataFrame:
    rows = []
    for topic in db.query(Topic).order_by(Topic.id):
        rows.append({"week": topic.week.number, "topic": topic.name,
                     "completed": topic.completed, "revision_required": topic.revision_required,
                     "not_applicable": topic.not_applicable})
    return pd.DataFrame(rows)


def export_csv(df: pd.DataFrame, export_directory: Path, filename: str) -> Path:
    export_directory.mkdir(parents=True, exist_ok=True)
    path = export_directory / filename
    df.to_csv(path, index=False)
    return path


def export_pdf(df: pd.DataFrame, export_directory: Path, filename: str, title: str) -> Path:
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
    except ImportError:
        raise RuntimeError("reportlab is required for PDF export")
    export_directory.mkdir(parents=True, exist_ok=True)
    path = export_directory / filename
    pdf = canvas.Canvas(str(path), pagesize=A4)
    width, height = A4
    y = height - 40
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(40, y, title)
    y -= 30
    pdf.setFont("Helvetica", 8)
    for index, row in df.iterrows():
        text = " | ".join(str(value)[:80] for value in row.values)
        pdf.drawString(40, y, text)
        y -= 12
        if y < 40:
            pdf.showPage()
            pdf.setFont("Helvetica", 8)
            y = height - 40
    pdf.save()
    return path
