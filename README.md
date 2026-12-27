# AI Infrastructure Learning Tracker

A local-first Streamlit application for tracking a 20-week AI infrastructure learning roadmap.

## Requirements

- Python 3.11 or newer
- macOS, Linux, or Windows

## Setup

```bash
cd /Users/vinod/AI-Journey/dashboard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL shown by Streamlit, typically `http://localhost:8501`.

## Data and privacy

- SQLite database: `data/learning_tracker.db`
- Uploaded files and evidence: configured storage directory, default `./data`
- Backups: `<storage>/backups`
- PDF and CSV exports: `<storage>/exports`
- API keys are never required for core functionality.

The first launch seeds all five phases and 20 weeks. Seed operations are idempotent and do not overwrite learning progress.

## Learning Assistant

The **Learning Assistant** tab uses a local Ollama model. It is optional and requires no cloud API key.

```bash
brew services start ollama
ollama pull llama3.2
```

The assistant answers from the seeded roadmap, your progress, resource links, and local TXT, Markdown, DOCX, or PDF evidence uploaded through the application.
Open it from the **NVK Agent** floating chat button in the lower-right corner of every dashboard tab.

## Testing

```bash
pytest -q
```

## Main workflows

1. Use **Overview** for roadmap and assessment analytics.
2. Use **Learning Roadmap** to review all phases and weeks.
3. Use **Weekly Workspace** to complete topics, record study time, add reflections and review resources.
4. Use **Knowledge Assessments** to take a curated topic assessment and preserve attempts.
5. Use **Notes & Evidence** to upload PDF, Markdown, TXT, DOCX, PNG, JPG or JPEG files locally.
6. Use **Weak Areas** to review low-scoring and revision topics.
7. Use **Reports** for CSV/PDF exports and progress views.
8. Use **Settings** to change storage limits, passing threshold and database backup/restore.

## Mastery rules

A week is mastered when all required topics are complete or explicitly N/A, a learning explanation is recorded, hands-on items are complete or N/A, an assessment meets the configured passing threshold, and evidence/notes are present or explicitly not required.
# AI-Infra-learning-tracker-app
