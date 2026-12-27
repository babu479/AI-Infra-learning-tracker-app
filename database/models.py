from datetime import datetime
from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text, DateTime, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Phase(Base, TimestampMixin):
    __tablename__ = "phases"
    id: Mapped[int] = mapped_column(primary_key=True)
    number: Mapped[int] = mapped_column(Integer, unique=True)
    name: Mapped[str] = mapped_column(String(200))
    goal: Mapped[str] = mapped_column(Text, default="")
    expected_outcome: Mapped[str] = mapped_column(Text, default="")
    weeks: Mapped[list["Week"]] = relationship(back_populates="phase", cascade="all, delete-orphan")

class Week(Base, TimestampMixin):
    __tablename__ = "weeks"
    id: Mapped[int] = mapped_column(primary_key=True)
    number: Mapped[int] = mapped_column(Integer, unique=True)
    title: Mapped[str] = mapped_column(String(200))
    objective: Mapped[str] = mapped_column(Text, default="")
    learning_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[str] = mapped_column(String(40), default="Not Started")
    weekly_notes: Mapped[str] = mapped_column(Text, default="")
    learning_explanation: Mapped[str] = mapped_column(Text, default="")
    weekly_reflection: Mapped[str] = mapped_column(Text, default="")
    evidence_not_required: Mapped[bool] = mapped_column(Boolean, default=False)
    phase_id: Mapped[int] = mapped_column(ForeignKey("phases.id"))
    phase: Mapped[Phase] = relationship(back_populates="weeks")
    topics: Mapped[list["Topic"]] = relationship(back_populates="week", cascade="all, delete-orphan")
    activities: Mapped[list["LearningActivity"]] = relationship(back_populates="week", cascade="all, delete-orphan")
    sessions: Mapped[list["StudySession"]] = relationship(back_populates="week", cascade="all, delete-orphan")
    reflections: Mapped[list["WeeklyReflection"]] = relationship(back_populates="week", cascade="all, delete-orphan")

class Topic(Base, TimestampMixin):
    __tablename__ = "topics"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(300))
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    revision_required: Mapped[bool] = mapped_column(Boolean, default=False)
    explanation: Mapped[str] = mapped_column(Text, default="")
    not_applicable: Mapped[bool] = mapped_column(Boolean, default=False)
    custom: Mapped[bool] = mapped_column(Boolean, default=False)
    week_id: Mapped[int] = mapped_column(ForeignKey("weeks.id"))
    week: Mapped[Week] = relationship(back_populates="topics")
    masteries: Mapped[list["TopicMastery"]] = relationship(back_populates="topic", cascade="all, delete-orphan")

class LearningResource(Base, TimestampMixin):
    __tablename__ = "learning_resources"
    id: Mapped[int] = mapped_column(primary_key=True)
    week_id: Mapped[int] = mapped_column(ForeignKey("weeks.id"))
    title: Mapped[str] = mapped_column(String(300))
    url: Mapped[str] = mapped_column(String(1000))
    resource_type: Mapped[str] = mapped_column(String(40), default="Resource")

class LearningActivity(Base, TimestampMixin):
    __tablename__ = "learning_activities"
    id: Mapped[int] = mapped_column(primary_key=True)
    week_id: Mapped[int] = mapped_column(ForeignKey("weeks.id"))
    activity_type: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text, default="")
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    week: Mapped[Week] = relationship(back_populates="activities")

class StudySession(Base, TimestampMixin):
    __tablename__ = "study_sessions"
    id: Mapped[int] = mapped_column(primary_key=True)
    week_id: Mapped[int] = mapped_column(ForeignKey("weeks.id"))
    hours: Mapped[float] = mapped_column(Float)
    category: Mapped[str] = mapped_column(String(100), default="Other")
    notes: Mapped[str] = mapped_column(Text, default="")
    week: Mapped[Week] = relationship(back_populates="sessions")

class Assessment(Base, TimestampMixin):
    __tablename__ = "assessments"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(300))
    passing_score: Mapped[int] = mapped_column(Integer, default=80)
    question_ids: Mapped[str] = mapped_column(Text, default="")
    topic_ids: Mapped[str] = mapped_column(Text, default="")
    attempts: Mapped[list["AssessmentAttempt"]] = relationship(back_populates="assessment", cascade="all, delete-orphan")

class Question(Base, TimestampMixin):
    __tablename__ = "questions"
    id: Mapped[int] = mapped_column(primary_key=True)
    topic_id: Mapped[int | None] = mapped_column(ForeignKey("topics.id"), nullable=True)
    topic_name: Mapped[str] = mapped_column(String(300), default="")
    question_type: Mapped[str] = mapped_column(String(40))
    prompt: Mapped[str] = mapped_column(Text)
    options: Mapped[str] = mapped_column(Text, default="")
    correct_answer: Mapped[str] = mapped_column(Text)
    explanation: Mapped[str] = mapped_column(Text, default="")

class Answer(Base, TimestampMixin):
    __tablename__ = "answers"
    id: Mapped[int] = mapped_column(primary_key=True)
    attempt_id: Mapped[int] = mapped_column(ForeignKey("assessment_attempts.id"))
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"))
    submitted_answer: Mapped[str] = mapped_column(Text)
    score: Mapped[float] = mapped_column(Float, default=0)
    feedback: Mapped[str] = mapped_column(Text, default="")

class AssessmentAttempt(Base, TimestampMixin):
    __tablename__ = "assessment_attempts"
    id: Mapped[int] = mapped_column(primary_key=True)
    assessment_id: Mapped[int] = mapped_column(ForeignKey("assessments.id"))
    score: Mapped[float] = mapped_column(Float, default=0)
    passed: Mapped[bool] = mapped_column(Boolean, default=False)
    weak_topic_ids: Mapped[str] = mapped_column(Text, default="")
    assessment: Mapped[Assessment] = relationship(back_populates="attempts")
    answers: Mapped[list[Answer]] = relationship(cascade="all, delete-orphan")

class TopicMastery(Base, TimestampMixin):
    __tablename__ = "topic_masteries"
    id: Mapped[int] = mapped_column(primary_key=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id"), unique=True)
    status: Mapped[str] = mapped_column(String(40), default="Not Started")
    best_score: Mapped[float] = mapped_column(Float, default=0)
    attempt_count: Mapped[int] = mapped_column(Integer, default=0)
    last_reviewed: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    revision_count: Mapped[int] = mapped_column(Integer, default=0)
    topic: Mapped[Topic] = relationship(back_populates="masteries")

class UploadedEvidence(Base, TimestampMixin):
    __tablename__ = "uploaded_evidence"
    id: Mapped[int] = mapped_column(primary_key=True)
    original_filename: Mapped[str] = mapped_column(String(500))
    stored_filename: Mapped[str] = mapped_column(String(500))
    relative_path: Mapped[str] = mapped_column(String(1000))
    mime_type: Mapped[str] = mapped_column(String(200))
    file_size: Mapped[int] = mapped_column(Integer)
    description: Mapped[str] = mapped_column(Text, default="")
    tags: Mapped[str] = mapped_column(String(500), default="")
    evidence_type: Mapped[str] = mapped_column(String(50), default="Note")
    week_id: Mapped[int | None] = mapped_column(ForeignKey("weeks.id"), nullable=True)
    topic_id: Mapped[int | None] = mapped_column(ForeignKey("topics.id"), nullable=True)

class WeeklyReflection(Base, TimestampMixin):
    __tablename__ = "weekly_reflections"
    id: Mapped[int] = mapped_column(primary_key=True)
    week_id: Mapped[int] = mapped_column(ForeignKey("weeks.id"), unique=True)
    learned: Mapped[str] = mapped_column(Text, default="")
    completed: Mapped[str] = mapped_column(Text, default="")
    can_explain: Mapped[str] = mapped_column(Text, default="")
    struggled: Mapped[str] = mapped_column(Text, default="")
    revisit: Mapped[str] = mapped_column(Text, default="")
    study_next: Mapped[str] = mapped_column(Text, default="")
    week: Mapped[Week] = relationship(back_populates="reflections")

class ApplicationSettings(Base, TimestampMixin):
    __tablename__ = "application_settings"
    id: Mapped[int] = mapped_column(primary_key=True)
    storage_directory: Mapped[str] = mapped_column(String(1000), default="./data")
    max_upload_mb: Mapped[int] = mapped_column(Integer, default=25)
    passing_score: Mapped[int] = mapped_column(Integer, default=80)
    ollama_url: Mapped[str] = mapped_column(String(500), default="http://127.0.0.1:11434")
    ollama_model: Mapped[str] = mapped_column(String(200), default="llama3.2")
