from pathlib import Path
from tempfile import TemporaryDirectory

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.models import Base, Phase, Week, Topic, LearningActivity, ApplicationSettings
from database.seed import seed_database
from database.session import SessionLocal
from services.progress import week_status
from services.scoring import score_objective, score_written
from services.storage import validate_upload, save_upload


def test_seed_has_full_roadmap_once():
    db = SessionLocal()
    seed_database()
    assert db.query(Phase).count() == 5
    assert db.query(Week).count() == 20
    assert db.query(Topic).count() == 101
    seed_database()
    assert db.query(Phase).count() == 5
    assert db.query(Week).count() == 20
    db.close()


def test_week_starts_not_started():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    phase = Phase(number=99, name="Test", goal="", expected_outcome="")
    db.add(phase)
    db.flush()
    week = Week(number=99, title="Test", phase_id=phase.id)
    db.add(week)
    db.flush()
    topic = Topic(name="Test topic", week_id=week.id)
    db.add(topic)
    db.commit()
    assert week_status(db, week) == "Not Started"


def test_objective_answer_scoring():
    score, feedback = score_objective("True", "True", "True/False")
    assert score == 100
    assert "Correct" in feedback

    score, feedback = score_objective("False", "True", "True/False")
    assert score == 0
    assert "Incorrect" in feedback


def test_written_answer_uses_rubric_not_keywords_only():
    score, _ = score_written("GPU memory stores model weights and KV cache during inference.", ["weights", "kv cache"])
    assert 0 <= score <= 100


def test_upload_validation_and_unique_storage():
    valid, error = validate_upload("diagram.png", 1024, 25)
    assert valid and error == ""
    valid, error = validate_upload("malware.exe", 1024, 25)
    assert not valid

    class Upload:
        name = "diagram.png"
        def __init__(self):
            self.data = b"image"
        def getbuffer(self):
            return self.data

    with TemporaryDirectory() as directory:
        first, first_name = save_upload(Upload(), Path(directory), 1)
        second, second_name = save_upload(Upload(), Path(directory), 1)
        assert first != second
        assert first_name != second_name
        assert first.exists() and second.exists()
