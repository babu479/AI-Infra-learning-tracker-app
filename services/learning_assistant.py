import json
from pathlib import Path
from urllib import request
from urllib.error import HTTPError, URLError

from sqlalchemy.orm import Session

from database.models import LearningResource, Phase, Topic, UploadedEvidence, Week


def ollama_status(base_url: str = "http://127.0.0.1:11434") -> tuple[bool, str]:
    try:
        with request.urlopen(f"{base_url.rstrip('/')}/api/tags", timeout=8) as response:
            payload = json.loads(response.read().decode("utf-8"))
        models = [model.get("name", "") for model in payload.get("models", [])]
        return True, ", ".join(models) if models else "No models installed"
    except (URLError, HTTPError, TimeoutError) as exc:
        return False, str(exc)


def extract_document_text(file_path: Path, max_chars: int = 6000) -> str:
    if not file_path.exists():
        return ""
    suffix = file_path.suffix.lower()
    try:
        if suffix in (".txt", ".md"):
            text = file_path.read_text(encoding="utf-8", errors="replace")
        elif suffix == ".pdf":
            from pypdf import PdfReader
            text = "\n".join((page.extract_text() or "") for page in PdfReader(str(file_path)).pages)
        elif suffix == ".docx":
            from docx import Document
            text = "\n".join(paragraph.text for paragraph in Document(str(file_path)).paragraphs)
        else:
            text = ""
        return text[:max_chars].strip()
    except Exception:
        return ""


def build_roadmap_context(db: Session, storage_directory: str | None = None) -> str:
    sections = []
    for phase in db.query(Phase).order_by(Phase.number):
        sections.append(
            f"PHASE {phase.number}: {phase.name}\nGoal: {phase.goal}\n"
            f"Expected outcome: {phase.expected_outcome}"
        )
        for week in db.query(Week).filter(Week.phase_id == phase.id).order_by(Week.number):
            topics = db.query(Topic).filter(Topic.week_id == week.id).order_by(Topic.id).all()
            topic_names = [topic.name for topic in topics]
            resources = db.query(LearningResource).filter(LearningResource.week_id == week.id).all()
            resource_lines = [f"- {resource.title}: {resource.url}" for resource in resources]
            sections.append(
                f"WEEK {week.number}: {week.title}\n"
                f"Status: {week.status}\n"
                f"Objective: {week.objective}\n"
                f"Topics: {'; '.join(topic_names)}\n"
                f"Resources:\n{'\n'.join(resource_lines) if resource_lines else '- None listed'}"
            )
    evidence_sections = []
    if storage_directory:
        root = Path(storage_directory)
        if not root.is_absolute():
            root = (Path(__file__).resolve().parent.parent / root).resolve()
        for evidence in db.query(UploadedEvidence).order_by(UploadedEvidence.created_at.desc()).all():
            file_path = root / evidence.relative_path
            text = extract_document_text(file_path)
            if text:
                week = db.query(Week).get(evidence.week_id) if evidence.week_id else None
                evidence_sections.append(
                    f"UPLOADED SOURCE: {evidence.original_filename}\n"
                    f"Week: {week.number if week else 'Not assigned'}\n"
                    f"Type: {evidence.evidence_type}\n"
                    f"Description: {evidence.description}\n"
                    f"Content:\n{text}"
                )
    if evidence_sections:
        sections.append("LOCAL LEARNING DOCUMENTS\n" + "\n\n".join(evidence_sections))

    return "\n\n".join(sections)


def ask_ollama(
    question: str,
    roadmap_context: str,
    base_url: str = "http://127.0.0.1:11434",
    model: str = "llama3.2",
) -> str:
    system_prompt = (
        "You are the NVK Learning Assistant for a local AI Infrastructure learning tracker. "
        "Answer only from the supplied roadmap context and be transparent when something is not listed. "
        "Explain practical concepts clearly, identify week numbers and topic names, and recommend the next logical topic. "
        "Do not invent resources or progress."
    )
    prompt = (
        f"ROADMAP CONTEXT\n{roadmap_context}\n\n"
        f"USER QUESTION\n{question}"
    )
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        "options": {"temperature": 0.2},
    }
    data = json.dumps(payload).encode("utf-8")
    api_request = request.Request(
        f"{base_url.rstrip('/')}/api/chat",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with request.urlopen(api_request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))
        message = result.get("message", {})
        answer = message.get("content", "")
        return answer.strip() or "The model returned an empty response."
    except (URLError, HTTPError, TimeoutError) as exc:
        raise RuntimeError(f"Could not reach Ollama at {base_url}: {exc}") from exc
