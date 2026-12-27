from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Base

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "learning_tracker.db"
DATA_DIR.mkdir(parents=True, exist_ok=True)
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

def init_db():
    Base.metadata.create_all(engine)
    with engine.begin() as connection:
        columns = {row[1] for row in connection.exec_driver_sql("PRAGMA table_info(application_settings)")}
        if "ollama_url" not in columns:
            connection.exec_driver_sql("ALTER TABLE application_settings ADD COLUMN ollama_url VARCHAR(500) DEFAULT 'http://127.0.0.1:11434'")
        if "ollama_model" not in columns:
            connection.exec_driver_sql("ALTER TABLE application_settings ADD COLUMN ollama_model VARCHAR(200) DEFAULT 'llama3.2'")

def get_db():
    init_db()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
