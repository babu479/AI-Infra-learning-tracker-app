from sqlalchemy.orm import Session
from database.models import Week, Topic, Phase, AssessmentAttempt, StudySession

def week_status(db: Session, week: Week, passing_score: int = 80) -> str:
    from database.models import Assessment

    topics = db.query(Topic).filter(Topic.week_id == week.id).all()
    required_topics = [topic for topic in topics if not topic.custom]
    topics_done = bool(required_topics) and all(topic.completed or topic.not_applicable for topic in required_topics)
    hands_on_done = all(activity.completed or activity.activity_type != "Hands-on lab" for activity in week.activities)

    topic_ids = {str(topic.id) for topic in required_topics}
    assessment_passed = False
    for assessment in db.query(Assessment).all():
        assessment_topic_ids = {value for value in assessment.topic_ids.split(",") if value}
        if assessment_topic_ids and assessment_topic_ids.issubset(topic_ids) or topic_ids.intersection(assessment_topic_ids):
            if any(attempt.passed or attempt.score >= passing_score for attempt in assessment.attempts):
                assessment_passed = True
                break

    if topics_done and week.learning_explanation.strip() and hands_on_done and assessment_passed:
        status = "Mastered"
    elif any(topic.revision_required for topic in required_topics):
        status = "Revision Required"
    elif topics_done:
        status = "Assessment Pending" if not assessment_passed else "Learning Completed"
    elif any(topic.completed or topic.not_applicable for topic in required_topics):
        status = "In Progress"
    else:
        status = "Not Started"

    week.status = status
    return status

def overview_metrics(db: Session):
    weeks = db.query(Week).order_by(Week.number).all()
    for week in weeks:
        week_status(db, week)
    topics = db.query(Topic).all()
    completed_topics = sum(topic.completed or topic.not_applicable for topic in topics)
    attempts = db.query(AssessmentAttempt).all()
    study_hours = sum(session.hours for session in db.query(StudySession).all())
    completed_weeks = sum(week.status == "Mastered" for week in weeks)
    active = next((week for week in weeks if week.status != "Mastered"), weeks[0] if weeks else None)
    phase_progress = []
    for phase in db.query(Phase).order_by(Phase.number):
        phase_weeks = [w for w in weeks if w.phase_id == phase.id]
        mastered = sum(w.status == "Mastered" for w in phase_weeks)
        phase_progress.append((phase.name, round(mastered / len(phase_weeks) * 100, 1) if phase_weeks else 0))
    avg_score = round(sum(a.score for a in attempts) / len(attempts), 1) if attempts else 0
    return {
        "roadmap_progress": round(completed_topics / len(topics) * 100, 1) if topics else 0,
        "completed_weeks": completed_weeks,
        "active_week": active,
        "current_phase": active.phase if active else None,
        "topics_completed": completed_topics,
        "topics_remaining": len(topics) - completed_topics,
        "study_hours": round(study_hours, 1),
        "average_score": avg_score,
        "revision_topics": sum(topic.revision_required for topic in topics),
        "phase_progress": phase_progress,
    }
