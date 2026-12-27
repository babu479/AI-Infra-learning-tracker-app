from pathlib import Path
from uuid import uuid4
import shutil

ALLOWED_EXTENSIONS = {".pdf", ".md", ".txt", ".docx", ".png", ".jpg", ".jpeg"}

def validate_upload(filename: str, size: int, max_mb: int) -> tuple[bool, str]:
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        return False, f"Unsupported file type: {suffix or 'none'}"
    if size <= 0:
        return False, "The file is empty"
    if size > max_mb * 1024 * 1024:
        return False, f"File exceeds the {max_mb} MB limit"
    return True, ""

def save_upload(uploaded_file, storage_directory: Path, week_number: int | None = None) -> tuple[Path, str]:
    suffix = Path(uploaded_file.name).suffix.lower()
    subdir = storage_directory / (f"week_{week_number:02d}" if week_number else "attachments")
    subdir.mkdir(parents=True, exist_ok=True)
    unique_name = f"{uuid4().hex}{suffix}"
    destination = subdir / unique_name
    with destination.open("xb") as output:
        output.write(uploaded_file.getbuffer())
    return destination, unique_name

def delete_evidence_file(relative_path: str, storage_directory: Path) -> None:
    path = storage_directory / relative_path
    if path.exists():
        path.unlink()

def backup_database(database_path: Path, backup_directory: Path) -> Path:
    backup_directory.mkdir(parents=True, exist_ok=True)
    backup_path = backup_directory / f"learning_tracker_backup_{uuid4().hex[:8]}.db"
    shutil.copy2(database_path, backup_path)
    return backup_path

def restore_database(backup_path: Path, database_path: Path) -> None:
    if not backup_path.exists():
        raise FileNotFoundError("Backup file does not exist")
    shutil.copy2(backup_path, database_path)
