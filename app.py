import logging
import os
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from database.seed import seed_database
from database.session import SessionLocal, DB_PATH, DATA_DIR, init_db
from database.models import (
    ApplicationSettings, Assessment, AssessmentAttempt, Answer, LearningResource,
    LearningActivity, Phase, Question, StudySession, Topic, TopicMastery,
    UploadedEvidence, Week, WeeklyReflection,
)
from services.progress import overview_metrics, week_status
from services.question_bank import seed_question_bank
from services.scoring import parse_options, score_objective, score_written
from services.storage import validate_upload, save_upload, delete_evidence_file, backup_database, restore_database
from services.reports import weekly_report, assessment_report, topic_report, export_csv, export_pdf
from services.learning_assistant import ask_ollama, build_roadmap_context, ollama_status

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("ai_infrastructure_tracker")

st.set_page_config(page_title="AI Infrastructure Learning Tracker", page_icon="AI", layout="wide")

CSS = """
<style>
:root {
  --app-bg: #eef3f8;
  --surface: #ffffff;
  --surface-strong: #f8fafc;
  --border: #dfe7ef;
  --text: #172033;
  --muted: #68758a;
  --blue: #2563eb;
  --cyan: #0891b2;
  --green: #15803d;
  --amber: #d97706;
}
[data-testid="stSidebar"] { display: none; }
[data-testid="stAppViewContainer"] {
  background:
    linear-gradient(135deg, rgba(37, 99, 235, 0.055), transparent 28%),
    linear-gradient(315deg, rgba(8, 145, 178, 0.055), transparent 32%),
    var(--app-bg);
}
[data-testid="stHeader"] { background: rgba(238, 243, 248, 0.82); }
.block-container { padding-top: 1.1rem; padding-bottom: 2.5rem; max-width: 1500px; }
[data-testid="stTabs"] { border-bottom: 1px solid var(--border); }
button[data-baseweb="tab"] {
  height: 54px;
  padding: 0 16px;
  border-radius: 8px 8px 0 0;
  color: var(--muted);
  font-weight: 650;
}
button[data-baseweb="tab"]:hover { background: rgba(37, 99, 235, 0.07); color: var(--blue); }
button[aria-selected="true"] { border-bottom: 3px solid var(--blue) !important; color: var(--blue) !important; }
[data-testid="stMetric"] {
  background: var(--surface);
  border: 1px solid var(--border);
  border-top: 3px solid var(--blue);
  border-radius: 8px;
  padding: 15px 16px 12px;
  box-shadow: 0 8px 24px rgba(27, 45, 76, 0.055);
}
[data-testid="stMetricLabel"] { color: var(--muted); font-weight: 700; }
[data-testid="stMetricValue"] { color: var(--text); }
[data-testid="stExpander"] {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 8px;
  box-shadow: 0 5px 18px rgba(27, 45, 76, 0.045);
}
[data-testid="stDataFrame"], [data-testid="stDataFrameResizable"] {
  border: 1px solid var(--border);
  border-radius: 8px;
  overflow: hidden;
}
[data-testid="stAlert"] { border-radius: 8px; }
.status-pill { display:inline-block; border-radius:999px; padding:5px 10px; font-size:12px; font-weight:750; }
.small-muted { color:var(--muted); font-size:13px; }
.resource-link { text-decoration:none; }
[data-testid="stPopover"] {
  position: fixed;
  right: 24px;
  bottom: 24px;
  z-index: 1000;
}
[data-baseweb="popover"] { max-width: 380px; }
[data-testid="stPopoverButton"] {
  min-height: 48px;
  border-radius: 24px;
  box-shadow: 0 12px 32px rgba(27, 45, 76, 0.22);
  font-weight: 800;
  padding-inline: 18px;
}
h1 { letter-spacing: 0; }
@media (prefers-color-scheme: dark) {
  :root { --app-bg:#0f1724; --surface:#172233; --surface-strong:#1b293c; --border:#2d3b4d; --text:#eef4fb; --muted:#a8b4c4; }
  [data-testid="stHeader"] { background: rgba(15, 23, 36, 0.82); }
  [data-testid="stAppViewContainer"] { background: linear-gradient(135deg, rgba(37,99,235,0.07), transparent 30%), linear-gradient(315deg, rgba(8,145,178,0.06), transparent 34%), var(--app-bg); }
  [data-testid="stMetric"], [data-testid="stExpander"] { box-shadow: 0 10px 24px rgba(0, 0, 0, 0.16); }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

init_db()
seed_database()


def db_session():
    return SessionLocal()


def settings(db):
    item = db.query(ApplicationSettings).first()
    if not item:
        item = ApplicationSettings()
        db.add(item)
        db.commit()
        db.refresh(item)
    return item


def status_pill(status):
    colors = {"Not Started":"#64748b", "In Progress":"#2563eb", "Learning Completed":"#0e7490",
              "Assessment Pending":"#d97706", "Revision Required":"#dc2626", "Mastered":"#15803d"}
    color = colors.get(status, "#64748b")
    return f'<span class="status-pill" style="background:{color}18;color:{color}">{status}</span>'


def overview_page(db):
    st.title("AI Infrastructure Learning Tracker")
    st.caption("20-week roadmap progress | Platform Engineering to AI Infrastructure")
    metrics = overview_metrics(db)
    active = metrics["active_week"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Roadmap progress", f'{metrics["roadmap_progress"]:.1f}%')
    c2.metric("Completed weeks", f'{metrics["completed_weeks"]} / 20')
    c3.metric("Topics completed", metrics["topics_completed"])
    c4.metric("Topics remaining", metrics["topics_remaining"])

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Study hours", f'{metrics["study_hours"]:.1f} h')
    c2.metric("Average assessment", f'{metrics["average_score"]:.1f}%')
    c3.metric("Revision topics", metrics["revision_topics"])
    c4.metric("Current phase", metrics["current_phase"].name if metrics["current_phase"] else "Complete")

    if active:
        st.markdown("### Current week")
        left, right = st.columns([4, 1])
        left.info(f"Week {active.number}: {active.title}")
        if right.button("Open weekly workspace", width="stretch"):
            st.session_state.selected_week = active.number
            st.session_state.main_tabs = "Weekly Workspace"
            st.rerun()

    chart_col, trend_col = st.columns(2)
    with chart_col:
        st.markdown("### Weekly progress")
        weekly = weekly_report(db)
        weekly["progress"] = (weekly["topics_completed"] / weekly["topics_total"] * 100).round(1)
        fig = px.bar(weekly, x="week", y="progress", labels={"week":"Week", "progress":"Topics complete (%)"},
                     color_discrete_sequence=["#2563eb"])
        fig.update_layout(height=300, yaxis_range=[0,100], margin=dict(l=20,r=20,t=20,b=20))
        st.plotly_chart(fig, use_container_width=True)

    with trend_col:
        st.markdown("### Assessment score trend")
        attempts = db.query(AssessmentAttempt).order_by(AssessmentAttempt.created_at).all()
        if attempts:
            trend = pd.DataFrame({"Attempt": range(1, len(attempts)+1), "Score": [a.score for a in attempts]})
            fig = px.line(trend, x="Attempt", y="Score", markers=True, color_discrete_sequence=["#0891b2"])
            fig.update_layout(height=300, yaxis_range=[0,100], margin=dict(l=20,r=20,t=20,b=20))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Assessment scores will appear after the first attempt.")

    st.markdown("### Phase completion")
    phase_df = pd.DataFrame(metrics["phase_progress"], columns=["Phase", "Progress"])
    fig = px.bar(phase_df, x="Progress", y="Phase", orientation="h", color_discrete_sequence=["#15803d"])
    fig.update_layout(height=300, xaxis_range=[0,100], margin=dict(l=20,r=20,t=20,b=20))
    st.plotly_chart(fig, use_container_width=True)


def roadmap_page(db):
    st.title("Learning Roadmap")
    for phase in db.query(Phase).order_by(Phase.number):
        phase_weeks = db.query(Week).filter(Week.phase_id == phase.id).order_by(Week.number).all()
        completed = sum(w.status == "Mastered" for w in phase_weeks)
        with st.expander(f"Phase {phase.number}: {phase.name} — {completed}/{len(phase_weeks)} weeks mastered", expanded=phase.number == 1):
            st.write(f"**Goal:** {phase.goal}")
            st.write(f"**Expected outcome:** {phase.expected_outcome}")
            for week in phase_weeks:
                status = week_status(db, week, settings(db).passing_score)
                week.status = status
                c1, c2, c3 = st.columns([1,5,2])
                c1.write(f"**Week {week.number}**")
                c2.write(week.title)
                c3.markdown(status_pill(status), unsafe_allow_html=True)
            db.commit()


def weekly_workspace(db):
    st.title("Weekly Workspace")
    weeks = db.query(Week).order_by(Week.number).all()
    default_index = max(0, st.session_state.get("selected_week", 1) - 1)
    selected_number = st.selectbox("Select week", [w.number for w in weeks], index=default_index,
                                   format_func=lambda n: f"Week {n} — {next(w.title for w in weeks if w.number == n)}")
    week = db.query(Week).filter(Week.number == selected_number).one()

    st.subheader(f"Week {week.number}: {week.title}")
    st.caption(f"Phase {week.phase.number} — {week.phase.name}")
    st.write(week.objective)

    tab_topics, tab_study, tab_evidence, tab_reflection = st.tabs(["Topics", "Study plan", "Evidence", "Reflection"])

    with tab_topics:
        for topic in db.query(Topic).filter(Topic.week_id == week.id).order_by(Topic.id):
            c1, c2, c3 = st.columns([1,5,2])
            completed = c1.checkbox("Complete", value=topic.completed, key=f"topic_complete_{topic.id}")
            c2.write(topic.name)
            revision = c3.checkbox("Revision", value=topic.revision_required, key=f"topic_revision_{topic.id}")
            topic.completed = completed
            topic.revision_required = revision
        custom_topic = st.text_input("Add a custom topic")
        if st.button("Add custom topic") and custom_topic.strip():
            db.add(Topic(name=custom_topic.strip(), week_id=week.id, custom=True))
            db.commit()
            st.rerun()

        week.learning_explanation = st.text_area("Learning explanation — explain this week's concepts in your own words",
                                                  value=week.learning_explanation, height=140)
        week.evidence_not_required = st.checkbox("Evidence is not required for this week", value=week.evidence_not_required)
        if st.button("Save topic progress", type="primary"):
            db.commit()
            st.success("Topic progress and explanation saved.")

    with tab_study:
        default_allocations = {"Videos and courses":3.0, "Documentation and architecture diagrams":1.5,
                               "Hands-on labs":2.0, "Revision and notes":1.0}
        st.markdown("**Recommended allocation: 7.5 hours**")
        activity_rows = db.query(LearningActivity).filter(LearningActivity.week_id == week.id).all()
        for activity in activity_rows:
            activity.completed = st.checkbox(activity.activity_type, value=activity.completed, key=f"activity_{activity.id}")
        st.divider()
        for category, default_hours in default_allocations.items():
            with st.expander(category):
                hours = st.number_input("Actual recorded hours", min_value=0.0, max_value=100.0,
                                        value=default_hours if not db.query(StudySession).filter(StudySession.week_id == week.id,
                                        StudySession.category == category).first() else db.query(StudySession).filter(StudySession.week_id == week.id,
                                        StudySession.category == category).first().hours,
                                        step=0.5, key=f"hours_{selected_number}_{category}")
                if st.button(f"Record {category}", key=f"record_{selected_number}_{category}"):
                    session = db.query(StudySession).filter(StudySession.week_id == week.id, StudySession.category == category).first()
                    if session:
                        session.hours = hours
                    else:
                        db.add(StudySession(week_id=week.id, category=category, hours=hours))
                    db.commit()
                    st.success("Study time recorded.")
        total = sum(s.hours for s in db.query(StudySession).filter(StudySession.week_id == week.id))
        st.metric("Recorded study time", f"{total:.1f} hours")

    with tab_evidence:
        evidence = db.query(UploadedEvidence).filter(UploadedEvidence.week_id == week.id).all()
        for item in evidence:
            c1, c2 = st.columns([5,1])
            c1.write(f"**{item.original_filename}** — {item.evidence_type} — {item.created_at.strftime('%Y-%m-%d')}")
            c2.write(item.description)

    with tab_reflection:
        reflection = db.query(WeeklyReflection).filter(WeeklyReflection.week_id == week.id).first()
        if not reflection:
            reflection = WeeklyReflection(week_id=week.id)
            db.add(reflection)
            db.flush()
        fields = [("learned","What I learned"),("completed","What I completed"),("can_explain","What I can explain"),
                  ("struggled","What I struggled with"),("revisit","What I should revisit"),("study_next","What I should study next")]
        values = {}
        for key, label in fields:
            values[key] = st.text_area(label, value=getattr(reflection,key), key=f"reflection_{week.id}_{key}", height=80)
        if st.button("Save weekly reflection"):
            for key, value in values.items():
                setattr(reflection, key, value)
            week.weekly_reflection = values["learned"]
            db.commit()
            st.success("Weekly reflection saved.")

    st.markdown("### Required resources")
    resources = db.query(LearningResource).filter(LearningResource.week_id == week.id).all()
    if resources:
        for resource in resources:
            st.markdown(f"- [{resource.title}]({resource.url})")
    else:
        st.caption("No week-specific resource was supplied in the roadmap. Use the Phase 1 course links and notes for cross-cutting study.")


def assessment_page(db):
    st.title("Knowledge Assessments")
    setting = settings(db)
    seed_question_bank(db)

    if "assessment_questions" not in st.session_state:
        st.session_state.assessment_questions = []

    if not st.session_state.assessment_questions:
        topics = db.query(Topic).all()
        choices = {f"W{topic.week.number}: {topic.name}": topic.id for topic in topics}
        selected = st.multiselect("Select roadmap topics", list(choices), default=[])
        if st.button("Start Knowledge Assessment", type="primary"):
            ids = [choices[name] for name in selected]
            if not ids:
                st.warning("Select at least one topic.")
            else:
                questions = db.query(Question).filter(Question.topic_id.in_(ids)).all()
                if not questions:
                    st.warning("No curated questions exist for those topics yet. Add questions or select another topic.")
                else:
                    assessment = Assessment(title=f"Assessment for {len(ids)} selected topics", passing_score=setting.passing_score,
                                            topic_ids=",".join(map(str, ids)), question_ids=",")
                    db.add(assessment)
                    db.flush()
                    st.session_state.assessment_questions = [q.id for q in questions]
                    st.session_state.assessment_index = 0
                    st.session_state.assessment_answers = {}
                    st.session_state.assessment_id = assessment.id
                    db.commit()
                    st.rerun()
    else:
        index = st.session_state.assessment_index
        question_ids = st.session_state.assessment_questions
        st.progress((index + 1) / len(question_ids), text=f"Question {index + 1} of {len(question_ids)}")
        question = db.query(Question).get(question_ids[index])
        st.subheader(question.prompt)
        st.caption(f"Type: {question.question_type} | Topic: {question.topic_name}")

        key = f"answer_{question.id}"
        options = parse_options(question.options)
        if not options:
            options = ["True", "False"]
        answer = st.radio("Choose one answer", options, key=key)

        if st.button("Submit answer", type="primary"):
            score, feedback = score_objective(answer, question.correct_answer, question.question_type)
            st.session_state.assessment_answers[question.id] = (answer, score, feedback)
            if index + 1 < len(question_ids):
                st.session_state.assessment_index += 1
                st.rerun()
            else:
                attempt = AssessmentAttempt(assessment_id=st.session_state.assessment_id,
                                           score=sum(v[1] for v in st.session_state.assessment_answers.values()) / len(question_ids),
                                           passed=False)
                attempt.passed = attempt.score >= setting.passing_score
                db.add(attempt)
                db.flush()
                weak_ids = []
                for qid, (submitted, score, feedback) in st.session_state.assessment_answers.items():
                    q = db.query(Question).get(qid)
                    db.add(Answer(attempt_id=attempt.id, question_id=qid, submitted_answer=submitted,
                                  score=score, feedback=feedback))
                    if score < setting.passing_score:
                        if q.topic_id:
                            weak_ids.append(str(q.topic_id))
                            topic = db.query(Topic).get(q.topic_id)
                            topic.revision_required = True
                            mastery = db.query(TopicMastery).filter(TopicMastery.topic_id == q.topic_id).first()
                            if not mastery:
                                mastery = TopicMastery(topic_id=q.topic_id)
                                db.add(mastery)
                            mastery.attempt_count += 1
                            mastery.best_score = max(mastery.best_score, score)
                            mastery.status = "Revision Required" if score < setting.passing_score else "Mastered"
                            mastery.last_reviewed = datetime.utcnow()
                attempt.weak_topic_ids = ",".join(set(weak_ids))
                db.commit()
                st.session_state.assessment_results = {
                    "attempt": attempt.id, "score": attempt.score, "passed": attempt.passed,
                }
                st.session_state.assessment_questions = []
                st.rerun()

        if st.session_state.assessment_answers:
            last_qid = question_ids[index-1] if index > 0 else None
            if last_qid in st.session_state.assessment_answers:
                submitted, score, feedback = st.session_state.assessment_answers[last_qid]
                previous = db.query(Question).get(last_qid)
                if score >= 100:
                    st.success(f"Correct — {score:.0f}/100")
                else:
                    st.error(f"Not quite — {score:.0f}/100")
                st.info(f"Correct answer: **{previous.correct_answer}**")
                st.write(feedback)
                st.caption(previous.explanation)

    if st.session_state.get("assessment_results"):
        result = st.session_state.pop("assessment_results")
        st.success(f"Assessment complete — score: {result['score']:.1f}%")
        if result["passed"]:
            st.info("Passing threshold met. Your score history is preserved for retakes.")
        else:
            st.warning("Passing threshold not met. Weak topics have been marked for revision.")


def evidence_page(db):
    st.title("Notes & Evidence")
    setting = settings(db)
    upload_tab, library_tab = st.tabs(["Upload evidence", "Saved library"])

    with upload_tab:
        c1, c2 = st.columns(2)
        weeks = db.query(Week).order_by(Week.number).all()
        week_number = c1.selectbox("Week", [w.number for w in weeks], format_func=lambda n: f"Week {n}", key="evidence_week")
        week = db.query(Week).filter(Week.number == week_number).one()
        topics = db.query(Topic).filter(Topic.week_id == week.id).all()
        topic_name = c2.selectbox("Topic", ["General / not topic-specific"] + [t.name for t in topics])
        evidence_type = st.selectbox("Evidence type", ["Note","Screenshot","Architecture Diagram","Lab Evidence","Document"])
        description = st.text_area("Description")
        tags = st.text_input("Tags (comma-separated)")
        upload = st.file_uploader("Choose file", type=["pdf","md","txt","docx","png","jpg","jpeg"])

        if st.button("Save evidence", type="primary") and upload:
            valid, error = validate_upload(upload.name, upload.size, setting.max_upload_mb)
            if not valid:
                st.error(error)
            else:
                storage_directory = Path(setting.storage_directory)
                if not storage_directory.is_absolute():
                    storage_directory = (Path(__file__).resolve().parent / storage_directory).resolve()
                storage_directory.mkdir(parents=True, exist_ok=True)
                destination, unique_name = save_upload(upload, storage_directory, week_number)
                relative_path = destination.relative_to(storage_directory).as_posix()
                topic = next((t for t in topics if t.name == topic_name), None)
                db.add(UploadedEvidence(original_filename=upload.name, stored_filename=unique_name,
                                        relative_path=relative_path, mime_type=upload.type or "application/octet-stream",
                                        file_size=upload.size, description=description, tags=tags,
                                        evidence_type=evidence_type, week_id=week.id,
                                        topic_id=topic.id if topic else None))
                db.commit()
                st.success(f"Saved {upload.name} locally without overwriting existing files.")

    with library_tab:
        search = st.text_input("Search filename, description or tags")
        filter_type = st.selectbox("Filter", ["All"]+["Note","Screenshot","Architecture Diagram","Lab Evidence","Document"])
        rows = db.query(UploadedEvidence).all()
        for item in rows:
            if filter_type != "All" and item.evidence_type != filter_type:
                continue
            haystack = f"{item.original_filename} {item.description} {item.tags}".lower()
            if search.lower() not in haystack:
                continue
            c1, c2, c3 = st.columns([5,2,1])
            c1.markdown(f"**{item.original_filename}**  \n<span class='small-muted'>{item.evidence_type} | Week {item.week_id and db.query(Week).get(item.week_id).number or '-'} | {item.created_at.strftime('%Y-%m-%d %H:%M')}</span>", unsafe_allow_html=True)
            c2.write(item.description or "No description")
            if c3.button("Delete", key=f"delete_{item.id}"):
                st.session_state.confirm_delete = item.id

            if st.session_state.get("confirm_delete") == item.id:
                st.warning(f"Delete {item.original_filename}? This cannot be undone.")
                if st.button("Confirm delete", key=f"confirm_{item.id}"):
                    storage_directory = Path(setting.storage_directory)
                    if not storage_directory.is_absolute():
                        storage_directory = (Path(__file__).resolve().parent / storage_directory).resolve()
                    delete_evidence_file(item.relative_path, storage_directory)
                    db.delete(item)
                    db.commit()
                    st.session_state.confirm_delete = None
                    st.rerun()


def weak_areas_page(db):
    st.title("Weak Areas")
    topics = db.query(Topic).all()
    weak = [topic for topic in topics if topic.revision_required or
            (topic.masteries and topic.masteries[-1].status == "Revision Required")]
    if not weak:
        st.info("No weak areas are identified. Complete an assessment to build the revision dashboard.")
        return
    rows = []
    for topic in weak:
        mastery = db.query(TopicMastery).filter(TopicMastery.topic_id == topic.id).first()
        rows.append({"Topic":topic.name, "Latest score":mastery.best_score if mastery else 0,
                     "Attempts":mastery.attempt_count if mastery else 0,
                     "Last reviewed":mastery.last_reviewed.strftime("%Y-%m-%d") if mastery and mastery.last_reviewed else "Never",
                     "Recommendation":"Revisit the topic and complete a targeted quiz."})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def reports_page(db):
    st.title("Reports & Analytics")
    tab1, tab2, tab3, tab4 = st.tabs(["Weekly progress","Phase progress","Assessment history","Study and mastery"])
    setting = settings(db)
    export_dir = Path(setting.storage_directory)
    if not export_dir.is_absolute():
        export_dir = (Path(__file__).resolve().parent / export_dir).resolve()
    export_dir = export_dir / "exports"

    with tab1:
        df = weekly_report(db)
        st.dataframe(df, use_container_width=True, hide_index=True)
        c1, c2 = st.columns(2)
        if c1.button("Export weekly CSV"):
            path = export_csv(df, export_dir, "weekly_progress.csv")
            st.success(f"Saved locally: {path}")
        if c2.button("Export weekly PDF"):
            path = export_pdf(df, export_dir, "weekly_progress.pdf", "Weekly Progress Report")
            st.success(f"Saved locally: {path}")

    with tab2:
        metrics = overview_metrics(db)
        df = pd.DataFrame(metrics["phase_progress"], columns=["phase","progress_percent"])
        st.dataframe(df, use_container_width=True, hide_index=True)

    with tab3:
        df = assessment_report(db)
        st.dataframe(df, use_container_width=True, hide_index=True)

    with tab4:
        df_topic = topic_report(db)
        hours = pd.DataFrame([{"week":s.week.number,"category":s.category,"hours":s.hours} for s in db.query(StudySession).all()])
        st.subheader("Topic mastery")
        st.dataframe(df_topic, use_container_width=True, hide_index=True)
        st.subheader("Study hours")
        if not hours.empty:
            st.dataframe(hours, use_container_width=True, hide_index=True)
            fig = px.bar(hours.groupby("category", as_index=False)["hours"].sum(), x="category", y="hours")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No study sessions recorded yet.")


def learning_assistant_page(db, compact=False):
    if not compact:
        st.title("Learning Assistant")
    setting = settings(db)
    ollama_url = getattr(setting, "ollama_url", "http://127.0.0.1:11434")
    ollama_model = getattr(setting, "ollama_model", "llama3.2")

    connected, model_status = ollama_status(ollama_url)
    if connected:
        st.caption(f"NVK Agent online — {model_status}")
    else:
        st.warning("Ollama is unavailable. Start it with `brew services start ollama`.")

    if compact and st.button("Clear chat", key="clear_nvk_chat", width="stretch"):
        st.session_state.learning_chat = [
            {"role": "assistant", "content": "Ask me about roadmap topics, videos, weeks, weak areas, or what to study next."}
        ]
        st.rerun()

    if "learning_chat" not in st.session_state:
        st.session_state.learning_chat = [
            {"role": "assistant", "content": "Ask me about roadmap topics, videos, weeks, weak areas, or what to study next."}
        ]

    suggested = [
        "What topics does Week 7 cover?",
        "What should I study after Week 7?",
        "Which topics are in Week 17?",
        "Explain PagedAttention for an interview.",
    ]
    cols = st.columns(2)
    for index, prompt in enumerate(suggested):
        if cols[index % 2].button(prompt, key=f"suggested_{index}", width="stretch"):
            st.session_state.pending_learning_question = prompt

    if compact:
        recent_messages = st.session_state.learning_chat[-6:]
    else:
        recent_messages = st.session_state.learning_chat
    for message in recent_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input("Ask about your roadmap or learning documents")
    if "pending_learning_question" in st.session_state:
        question = st.session_state.pop("pending_learning_question")

    if question:
        st.session_state.learning_chat.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Building a grounded answer..."):
                try:
                    context = build_roadmap_context(db, setting.storage_directory)
                    answer = ask_ollama(question, context, ollama_url, ollama_model)
                except RuntimeError as exc:
                    answer = f"I could not answer because the local model is unavailable: {exc}"
                st.markdown(answer)
        st.session_state.learning_chat.append({"role": "assistant", "content": answer})


def settings_page(db):
    st.title("Settings")
    setting = settings(db)
    storage_text = st.text_input("Local storage directory", value=setting.storage_directory)
    max_mb = st.number_input("Maximum upload size (MB)", min_value=1, max_value=500, value=setting.max_upload_mb)
    passing = st.number_input("Assessment passing threshold (%)", min_value=1, max_value=100, value=setting.passing_score)
    ollama_url = st.text_input("Ollama URL", value=getattr(setting, "ollama_url", "http://127.0.0.1:11434"))
    ollama_model = st.text_input("Ollama model", value=getattr(setting, "ollama_model", "llama3.2"))
    if st.button("Save settings", type="primary"):
        setting.storage_directory = storage_text
        setting.max_upload_mb = int(max_mb)
        setting.passing_score = int(passing)
        setting.ollama_url = ollama_url
        setting.ollama_model = ollama_model
        db.commit()
        st.success("Settings saved.")

    st.divider()
    st.subheader("Database backup")
    if st.button("Create database backup"):
        storage = Path(setting.storage_directory)
        if not storage.is_absolute():
            storage = (Path(__file__).resolve().parent / storage).resolve()
        path = backup_database(DB_PATH, storage / "backups")
        st.success(f"Backup created: {path}")

    st.subheader("Restore database")
    backup_file = st.file_uploader("Select SQLite backup", type=["db","sqlite","sqlite3"])
    if st.button("Restore selected backup") and backup_file:
        st.warning("Restoring replaces the current database. Restart the app after restore.")
        temp = DATA_DIR / "restore_upload.db"
        temp.write_bytes(backup_file.getbuffer())
        restore_database(temp, DB_PATH)
        temp.unlink(missing_ok=True)
        st.success("Database restored. Restart Streamlit to reconnect safely.")


PAGE_HANDLERS = {
    "Overview": overview_page,
    "Learning Roadmap": roadmap_page,
    "Weekly Workspace": weekly_workspace,
    "Knowledge Assessments": assessment_page,
    "Notes & Evidence": evidence_page,
    "Weak Areas": weak_areas_page,
    "Reports": reports_page,
    "Settings": settings_page,
}

brand_col, action_col = st.columns([1, 4], vertical_alignment="center")
with brand_col:
    st.markdown(
        "<div style='display:inline-flex;align-items:center;gap:10px;'>"
        "<div style='height:48px;width:48px;border-radius:8px;background:linear-gradient(135deg,#2563eb,#0891b2);"
        "display:flex;align-items:center;justify-content:center;color:white;font-size:18px;font-weight:850;'>NVK</div>"
        "<div><strong style='font-size:16px;'>AI Infrastructure</strong><br>"
        "<span style='color:#68758a;font-size:12px;'>Learning Tracker</span></div></div>",
        unsafe_allow_html=True,
    )
with action_col:
    st.markdown("### Build the skills. Demonstrate the mastery.")
    st.caption("One topic, one lab, one clear explanation at a time. Keep moving toward production-ready AI infrastructure.")

TAB_NAMES = [
    "Overview",
    "Learning Roadmap",
    "Weekly Workspace",
    "Knowledge Assessments",
    "Notes & Evidence",
    "Weak Areas",
    "Reports",
    "Settings",
]

if "main_tabs" not in st.session_state:
    st.session_state.main_tabs = "Overview"

tabs = st.tabs(
    TAB_NAMES,
    default=st.session_state.main_tabs,
    key="main_tabs",
)

with db_session() as db:
    seed_question_bank(db)
    for tab_name, tab in zip(TAB_NAMES, tabs):
        with tab:
            PAGE_HANDLERS[tab_name](db)

    chat = st.popover("NVK Agent", icon=":material/smart_toy:", key="nvk_agent", width="stretch")
    with chat:
        learning_assistant_page(db, compact=True)
