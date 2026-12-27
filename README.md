# AI Infrastructure Learning Tracker

A local-first learning and evidence-tracking application for a 20-week transition from Platform Engineering or DevOps into AI Infrastructure Engineering.

The application uses Streamlit, SQLite, SQLAlchemy, Pandas, Plotly, Pydantic and local Ollama. It records roadmap progress, study time, assessments, weak areas, reflections and uploaded evidence entirely on the user's computer.

## Application Architecture

```mermaid
flowchart TD
    U([User in Browser]):::user

    subgraph EXPERIENCE[Dashboard Experience]
        ST[Streamlit Application]:::frontend
        UI[Tab Navigation and Chat UI]:::frontend
        OV[Overview]:::feature
        RM[Learning Roadmap]:::feature
        WW[Weekly Workspace]:::feature
        KA[Knowledge Assessments]:::feature
        NE[Notes and Evidence]:::feature
        WA[Weak Areas]:::feature
        RP[Reports]:::feature
        SET[Settings]:::feature
        AG[NVK Agent Floating Chat]:::agent
    end

    subgraph BUSINESS[Python Application Services]
        BL[Application Services]:::service
        PS[Progress and Mastery]:::service
        QS[Question Bank and Scoring]:::service
        FS[Upload and File Management]:::service
        RS[CSV and PDF Reports]:::service
    end

    subgraph DATA[Local Data and Storage]
        ORM[SQLAlchemy ORM]:::data
        DB[(SQLite learning_tracker.db)]:::database
        LD[(Local Data Directory)]:::storage
        NOTES[Notes and Markdown]:::file
        PDF[PDF and DOCX]:::file
        IMG[Screenshots and Diagrams]:::file
        EXP[CSV and PDF Exports]:::file
        BAK[Database Backups]:::file
    end

    subgraph AI[Local AI Assistant]
        CT[Roadmap and Document Context Builder]:::agent
        OLL[Ollama API localhost:11434]:::ollama
        LM[Local llama3.2 Model]:::model
    end

    U ==>|Local HTTPS| ST
    ST ==>|User interface| UI
    UI --> OV
    UI --> RM
    UI --> WW
    UI --> KA
    UI --> NE
    UI --> WA
    UI --> RP
    UI --> SET

    ST ==>|Application calls| BL
    BL --> PS
    BL --> QS
    BL --> FS
    BL --> RS

    PS --> ORM
    QS --> ORM
    FS --> ORM
    RS --> ORM

    ORM ==>|Read and write| DB
    FS ==>|Unique filenames| LD
    LD --> NOTES
    LD --> PDF
    LD --> IMG
    LD --> EXP
    LD --> BAK

    UI --> AG
    AG ==>|Ask question| CT
    CT ==>|Roadmap state| DB
    CT ==>|Learning documents| LD
    CT ==>|Grounded prompt| OLL
    OLL ==>|Generate answer| LM
    LM ==>|Chat response| AG

    click ST "#launch-the-application" "View launch instructions"
    click OV "#overview" "View dashboard overview"
    click WW "#weekly-workspace" "View weekly workspace"
    click KA "#knowledge-assessments" "View assessment workflow"
    click NE "#local-evidence-and-uploads" "View evidence and upload instructions"
    click AG "#nvk-agent-chatbot" "View NVK Agent setup"
    click DB "#backup-and-restore" "View database backup instructions"

    classDef user fill:#fef3c7,stroke:#d97706,color:#78350f,stroke-width:2px
    classDef frontend fill:#dbeafe,stroke:#2563eb,color:#1e3a8a,stroke-width:2px
    classDef feature fill:#ede9fe,stroke:#7c3aed,color:#4c1d95,stroke-width:2px
    classDef service fill:#cffafe,stroke:#0891b2,color:#164e63,stroke-width:2px
    classDef data fill:#dcfce7,stroke:#16a34a,color:#14532d,stroke-width:2px
    classDef database fill:#bbf7d0,stroke:#15803d,color:#14532d,stroke-width:3px
    classDef storage fill:#fee2e2,stroke:#dc2626,color:#7f1d1d,stroke-width:2px
    classDef file fill:#ffedd5,stroke:#ea580c,color:#7c2d12,stroke-width:1.5px
    classDef agent fill:#fce7f3,stroke:#db2777,color:#831843,stroke-width:2px
    classDef ollama fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e,stroke-width:2px
    classDef model fill:#f5d0fe,stroke:#a21caf,color:#701a75,stroke-width:2px

    style EXPERIENCE fill:#eff6ff,stroke:#60a5fa,stroke-width:2px
    style BUSINESS fill:#ecfeff,stroke:#22d3ee,stroke-width:2px
    style DATA fill:#f0fdf4,stroke:#4ade80,stroke-width:2px
    style AI fill:#fdf2f8,stroke:#f472b6,stroke-width:2px
```

The browser communicates only with the local Streamlit process. SQLAlchemy reads roadmap and learning state from SQLite, upload services write files to the local data directory, and the NVK Agent builds its answers from database context plus selected local documents. Ollama runs on the laptop and no personal learning data is sent to a cloud model.

## Table of Contents

1. [What the application provides](#what-the-application-provides)
2. [System requirements](#system-requirements)
3. [First-time installation](#first-time-installation)
4. [Launch the application](#launch-the-application)
5. [First dashboard setup](#first-dashboard-setup)
6. [Daily learning workflow](#daily-learning-workflow)
7. [Dashboard pages](#dashboard-pages)
8. [Knowledge assessments](#knowledge-assessments)
9. [NVK Agent chatbot](#nvk-agent-chatbot)
10. [Local evidence and uploads](#local-evidence-and-uploads)
11. [Learning status and mastery](#learning-status-and-mastery)
12. [Reports and exports](#reports-and-exports)
13. [Backup and restore](#backup-and-restore)
14. [Project structure](#project-structure)
15. [Testing](#testing)
16. [Privacy and security](#privacy-and-security)
17. [Troubleshooting](#troubleshooting)

## What the application provides

- Five learning phases and 20 weeks of seeded roadmap content
- Individual topic completion and revision flags
- Weekly learning objectives and required resources
- Custom topics for topics discovered during study
- Study-session time tracking
- Learning explanations and weekly reflections
- 10 choice-based questions for each roadmap topic
- Assessment attempts, scores and weak-topic identification
- Notes, screenshots, diagrams, lab evidence and documents
- Weekly, phase, assessment, topic and study-hours reporting
- CSV and PDF exports
- SQLite database backup and restore
- A private Ollama-powered NVK Agent chat widget
- Responsive tabbed dashboard navigation
- Light and dark theme support

## System requirements

### Required

- macOS, Linux or Windows
- Python 3.11 or newer
- At least 4 GB available RAM
- At least 5 GB available disk space
- A modern browser such as Safari, Chrome or Edge

### Optional for the chatbot

- Apple Silicon or another Ollama-supported system
- Ollama
- The `llama3.2` model or another compatible local model

## First-time installation

### 1. Open the terminal

Move into the project directory:

```bash
cd /Users/vinod/AI-Journey/dashboard
```

Replace the path if the project is stored elsewhere.

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

### 3. Activate the virtual environment

macOS or Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Python dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The main dependencies include:

- `streamlit`
- `SQLAlchemy`
- `pandas`
- `plotly`
- `pydantic`
- `pytest`
- `reportlab`
- `python-docx`
- `pypdf`

### 5. Install Ollama for the optional chatbot

On macOS with Homebrew:

```bash
brew install ollama
brew services start ollama
ollama pull llama3.2
```

On subsequent logins, Ollama can remain managed by Homebrew:

```bash
brew services start ollama
```

Check Ollama:

```bash
curl http://127.0.0.1:11434/api/tags
ollama list
```

The application can operate without Ollama. Its other features do not require an API key or paid service.

## Launch the application

Ensure the virtual environment is active, then run:

```bash
cd /Users/vinod/AI-Journey/dashboard
source .venv/bin/activate
streamlit run app.py
```

Open the URL printed by Streamlit:

```text
http://localhost:8501
```

Stop the application with `Ctrl+C` in the terminal.

## First dashboard setup

### 1. Open Overview

When the application starts for the first time, it creates:

```text
data/learning_tracker.db
```

It also seeds:

- Five phases
- 20 weeks
- 101 initial roadmap topics
- Resource links
- Ten question placeholders for each topic

Seed data is idempotent. Restarting or updating the application does not duplicate the roadmap.

### 2. Open Settings

Configure:

- Local storage directory
- Maximum upload size
- Assessment passing threshold
- Ollama URL
- Ollama model

The default values are:

```text
Storage directory: ./data
Maximum upload: 25 MB
Passing score: 80%
Ollama URL: http://127.0.0.1:11434
Ollama model: llama3.2
```

## Daily learning workflow

### Step 1: Open Weekly Workspace

Select the current roadmap week.

### Step 2: Review the topics

Read the week objective and required resources. Mark topics complete only after studying and understanding them.

### Step 3: Record study time

Use the Study plan section to record actual time for:

- Videos and courses
- Documentation and architecture diagrams
- Hands-on labs
- Revision and notes

The recommended week allocation is 7.5 hours:

- Videos and courses: 3 hours
- Documentation and architecture diagrams: 1.5 hours
- Hands-on labs: 2 hours
- Revision and notes: 1 hour

### Step 4: Complete hands-on work

Mark hands-on activities complete or explicitly not applicable.

### Step 5: Record the learning explanation

Write an explanation in your own words. This is required for mastery.

### Step 6: Upload evidence

Add notes, diagrams, screenshots or lab evidence using Notes & Evidence.

### Step 7: Complete the assessment

Open Knowledge Assessments, select one or more topics and complete the choice-based questions.

### Step 8: Review weak areas

Open Weak Areas after a low-scoring attempt. Revisit the flagged topics and retake the assessment.

### Step 9: Save the weekly reflection

Record:

- What you learned
- What you completed
- What you can explain
- What you struggled with
- What you should revisit
- What to study next

## Dashboard pages

### Overview

Displays:

- Roadmap progress
- Mastered weeks
- Current week
- Current phase
- Completed and remaining topics
- Study hours
- Average assessment score
- Revision-topic count
- Weekly progress chart
- Assessment score trend
- Phase completion chart

### Learning Roadmap

Displays all five phases and 20 weeks, with current status and phase goals.

### Weekly Workspace

Provides topic tracking, custom topics, learning explanations, study sessions, activity completion and weekly reflections.

### Knowledge Assessments

Supports:

- Multiple-choice questions
- True/false questions
- Topic selection
- One question at a time
- Progress indication
- Immediate correct-answer feedback
- Retakes
- Attempt history
- Weak-topic recording

### Notes & Evidence

Provides:

- File uploads
- Topic and week assignment
- Evidence descriptions
- Tags
- Evidence filtering
- File search
- Image preview
- Confirmed file deletion

Allowed file types:

- PDF
- Markdown
- TXT
- DOCX
- PNG
- JPG
- JPEG

### Weak Areas

Identifies topics that:

- Have low scores
- Have repeated incorrect answers
- Are marked for revision
- Have not been reviewed recently

### Reports

Exports and displays:

- Weekly progress
- Phase progress
- Assessment history
- Topic mastery
- Study hours
- Overall summaries
- CSV and PDF files

### Settings

Controls:

- Storage directory
- Upload-size limit
- Passing threshold
- Ollama URL
- Ollama model
- Database backup
- Database restore

## Knowledge assessments

### Starting an assessment

1. Open Knowledge Assessments.
2. Select one or more roadmap topics.
3. Choose Start Knowledge Assessment.
4. Answer each question using the displayed choices.
5. Submit the final answer to calculate the attempt score.

### Scoring

Each submitted choice is scored objectively:

- Correct answer: 100 points
- Incorrect answer: 0 points

The attempt score is the average of all question scores.

### Retakes

Previous attempts remain in the database. Retaking an assessment does not erase earlier results.

### Weak-topic identification

Topics associated with incorrect answers are marked for revision and can be reviewed in Weak Areas.

## NVK Agent chatbot

The NVK Agent is a floating chat button in the lower-right corner of every dashboard tab.

### Ollama setup

Install Ollama and pull a model:

```bash
brew services start ollama
ollama pull llama3.2
```

The default configuration is:

```text
URL: http://127.0.0.1:11434
Model: llama3.2
```

Configure both values in Settings if using another Ollama URL or model.

### What the agent knows

The agent answers from:

- Five phases
- 20 week titles and objectives
- All roadmap topics
- Learning resources and URLs
- The current roadmap status
- Local TXT, Markdown, DOCX and PDF evidence
- Evidence descriptions and week assignments

### Example questions

```text
What topics does Week 7 cover?
What should I study after Week 7?
Which topics are in Week 17?
Explain PagedAttention for an interview.
Summarize my uploaded GPU notes.
What is the next topic in my current roadmap?
```

### Privacy

Ollama runs locally. No API key or cloud model is required for the NVK Agent.

## Local evidence and uploads

### Default storage layout

```text
data/
  learning_tracker.db
  notes/
  phase_1/
  phase_2/
  phase_3/
  phase_4/
  phase_5/
  screenshots/
  week_01/
  week_02/
  diagrams/
  attachments/
  exports/
  backups/
```

The application stores uploaded file bytes on disk. SQLite stores:

- Original filename
- Unique stored filename
- Relative storage path
- MIME type
- File size
- Week association
- Topic association
- Description
- Tags
- Upload date

### Upload protection

- Unique filenames prevent overwrites
- File extensions are validated
- File-size limits are configurable
- The original filename remains visible in the library

### File deletion

Deleting evidence requires confirmation. Deletion removes the database metadata and local file.

## Learning status and mastery

The application uses these states:

- Not Started
- In Progress
- Learning Completed
- Assessment Pending
- Revision Required
- Mastered

A week is mastered only when:

1. Required topics are complete or explicitly N/A.
2. A learning explanation is recorded.
3. Required hands-on work is complete or explicitly N/A.
4. An assessment attempt meets the configured passing threshold.
5. Evidence and notes are uploaded or evidence is explicitly marked not required.

The default assessment passing threshold is 80%.

## Reports and exports

### CSV

Reports can be exported as CSV under:

```text
<storage-directory>/exports/
```

### PDF

Reports can be exported as PDF under the configured exports directory.

### Available report types

- Weekly progress
- Phase progress
- Assessment history
- Topic mastery
- Study hours
- Overall learning summary

## Backup and restore

### Create a backup

1. Open Settings.
2. Choose Create database backup.
3. The SQLite backup is written to:

```text
<storage-directory>/backups/
```

### Restore a backup

1. Stop the Streamlit application.
2. Open Settings.
3. Upload a SQLite backup file.
4. Choose Restore selected backup.
5. Restart Streamlit.

Restoring replaces the current database. The operation is intended for a recoverable backup copy, not a periodic merge.

### Manual backup

The database can also be copied while the application is stopped:

```bash
cp data/learning_tracker.db data/learning_tracker.db.backup
```

## Project structure

```text
app.py                         Streamlit application and UI
config/.env.example            Optional configuration example
data/                          SQLite database and local evidence
  learning_tracker.db
database/
  models.py                   SQLAlchemy models
  session.py                  Database connection and safe schema updates
  seed.py                     Roadmap seed data
services/
  learning_assistant.py       Local Ollama integration
  progress.py                 Progress and mastery calculations
  question_bank.py            Assessment question generation
  reports.py                  CSV and PDF report generation
  scoring.py                  Assessment scoring
  storage.py                  Upload and backup helpers
requirements.txt
README.md
 tests/
  test_core.py
```

## Testing

Run all tests from the project directory:

```bash
cd /Users/vinod/AI-Journey/dashboard
source .venv/bin/activate
python -m pytest -q
```

The critical tests cover:

- Complete roadmap seeding
- Idempotent database seeding
- Fresh-week status
- Objective scoring
- Written rubric scoring
- Upload validation
- Unique stored filenames

## Privacy and security

- Personal notes remain on the laptop.
- Screenshots and documents are stored locally.
- Uploaded files are not written into SQLite.
- No API key is required by the core application.
- Ollama requests stay on the local Ollama endpoint unless configured otherwise.
- Do not commit `data/learning_tracker.db` or personal evidence to source control.
- Do not store API keys in source code or environment files committed to Git.
- Back up personal evidence separately if the laptop data is important.

## Troubleshooting

### Streamlit will not start

Recreate the environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

### Port 8501 is already in use

Start Streamlit on another port:

```bash
streamlit run app.py --server.port 8502
```

### Database connection or schema errors

Stop the application and create a backup before restarting:

```bash
cp data/learning_tracker.db data/learning_tracker.db.backup
streamlit run app.py
```

The application uses a safe schema update for new settings columns. Existing user progress should remain intact.

### Ollama cannot connect

Start and verify Ollama:

```bash
brew services start ollama
curl http://127.0.0.1:11434/api/tags
ollama list
```

Without Ollama running, the roadmap, assessments and reports remain available.

### Ollama model is missing

```bash
ollama pull llama3.2
```

### Uploaded file is rejected

Check:

- The file extension is supported.
- The file is not empty.
- The file is below the configured maximum size.

### PDF text is not available to the chatbot

The PDF must contain extractable text. Image-only PDFs may require OCR before the chatbot can read their content.

### Chat answer seems incomplete

Try:

- Asking for one week or topic at a time.
- Using the exact roadmap name.
- Reuploading the evidence with a clearer description.
- Using a larger local Ollama model if the laptop has sufficient memory.

## Updates

Before updating source code:

1. Stop the application.
2. Create a database backup.
3. Back up the configured evidence directory.
4. Pull or copy the update.
5. Reinstall dependencies if `requirements.txt` changed.
6. Restart Streamlit.

Do not delete `data/learning_tracker.db` during an update. The database and evidence are the user's learning history.
