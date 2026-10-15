# TalentOS — AI Resume Intelligence

TalentOS is a local, full-stack resume-to-role matching workspace. It extracts text from PDF resumes, identifies technical skills, measures role alignment, retrieves similar indexed profiles, and records completed evaluations.

**Author:** Tarun Kumar

> TalentOS is a decision-support tool. It must not be used as the sole basis for employment decisions.

## Features

- Modern Streamlit workspace with authentication, dashboard, evaluation flow, history, and workspace status.
- PDF resume parsing with pdfplumber.
- Curated technical-skill extraction and skill-gap analysis.
- Transparent compatibility score: 65% technical skill coverage and 35% semantic similarity.
- Similar-profile retrieval using a scikit-learn nearest-neighbor index.
- K-means profile clusters and an interactive 3D talent landscape.
- Deterministic, explainable resume feedback and interview follow-up suggestions.
- FastAPI backend with upload validation, CORS controls, health checks, and SQLite analysis history.

## Tech stack

| Layer | Technology |
| --- | --- |
| Frontend | Streamlit, Plotly |
| API | FastAPI, Uvicorn |
| Matching | scikit-learn, pandas, NumPy |
| Resume extraction | pdfplumber |
| Storage | SQLite |

## Project structure

    ATS_Updated/
    ├── app.py                 # Streamlit frontend
    ├── backend_api.py         # FastAPI service and SQLite history endpoints
    ├── ats_core.py            # Parsing, skills, scoring, search, clustering
    ├── rag_engine.py          # Explainable feedback generator
    ├── llm_engine.py          # Optional implicit-skill helper
    ├── resume_data_new.csv    # Indexed example profile dataset
    ├── requirements.txt       # Python dependencies
    └── ats_history.db         # Local runtime database

## Requirements

- Python 3.10 recommended
- Windows, macOS, or Linux
- A text-based PDF resume (scanned/image-only PDFs are not supported)

## Quick start

Create and activate a virtual environment from the project directory.

### Windows PowerShell

    py -3.10 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt

If PowerShell blocks activation:

    Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned

### macOS / Linux

    python3.10 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt

## Run the application

Start the backend first:

    .\.venv\Scripts\python.exe -m uvicorn backend_api:app --host 127.0.0.1 --port 8000

Start the frontend in a second terminal:

    .\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501

Open:

- Frontend: http://localhost:8501
- API documentation: http://127.0.0.1:8000/docs
- API health check: http://127.0.0.1:8000/health

Default development credentials:

    Username: admin
    Password: admin123

Change these before sharing or deploying the application.

## API endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | / | Service details |
| GET | /health | Backend and engine status |
| GET | /stats | Aggregate evaluation statistics |
| GET | /history | Evaluation history for a user |
| GET | /insights/talent-landscape | 3D profile-map data |
| POST | /match-resume | Analyze a PDF resume against a job description |

### POST /match-resume

Submit multipart/form-data with:

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| resume | PDF file | Yes | Text-based PDF, 10 MB limit by default |
| job_description | String | Yes | At least 80 characters |
| top_k | Integer | No | Similar profiles to return; 1–10, default 5 |
| username | String | No | History owner; defaults to anonymous |

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| ATS_API_URL | http://127.0.0.1:8000 | API address used by Streamlit |
| ATS_ADMIN_USERNAME | admin | Development login username |
| ATS_ADMIN_PASSWORD | admin123 | Development login password |
| ATS_DATASET_PATH | resume_data_new.csv | Indexed profile dataset path |
| ATS_DB_PATH | ats_history.db | SQLite database path |
| MAX_PDF_MB | 10 | Maximum PDF upload size in MB |
| CORS_ORIGINS | Local Streamlit URLs | Comma-separated allowed origins |

Example PowerShell configuration:

    $env:ATS_ADMIN_USERNAME = "your-admin-user"
    $env:ATS_ADMIN_PASSWORD = "use-a-strong-secret"
    $env:ATS_API_URL = "http://127.0.0.1:8000"

## How scoring works

1. Text is extracted from the uploaded PDF.
2. The system detects recognized technical skills in the resume and job description.
3. Skill coverage is the percentage of detected job skills evidenced in the resume.
4. Semantic similarity compares normalized TF-IDF representations of the resume and role description.
5. The final score is:

    Compatibility = 0.65 × skill coverage + 0.35 × semantic similarity

The 3D talent landscape is a PCA projection of indexed profile representations. It is for exploration only; distances and clusters are not candidate rankings.

## Local AI and RAG with Ollama

TalentOS can optionally generate a grounded local AI assessment after each
analysis. The retrieval layer selects the resume sentences most relevant to the
detected job skills, then sends only that evidence, the role requirements, and
the explainable matching results to Ollama.

Install Ollama from https://ollama.com, then pull the recommended local model:

    ollama pull qwen2.5:7b

Keep Ollama running:

    ollama serve

The API automatically uses Ollama at http://127.0.0.1:11434. When the model is
available, TalentOS shows a candidate summary, evidence highlights, targeted
interview questions, and suggested follow-up actions. If Ollama is offline,
the app remains fully usable with deterministic, rule-based feedback.

Optional configuration:

| Variable | Default | Purpose |
| --- | --- | --- |
| OLLAMA_URL | http://127.0.0.1:11434 | Local Ollama service address |
| OLLAMA_MODEL | qwen2.5:7b | Model used for grounded analysis |

## Production checklist

Before production use:

- Replace demo authentication with SSO or a secure identity provider.
- Store secrets in a managed secret store—never in source code.
- Put the frontend and API behind HTTPS.
- Add role-based access control, audit logging, rate limits, and file malware scanning.
- Replace local SQLite with managed PostgreSQL.
- Encrypt applicant data at rest and in transit; define retention and deletion policies.
- Validate the model against job-relevant criteria and audit it for bias and disparate impact.
- Keep humans accountable for final employment decisions.

## Troubleshooting

### Frontend says the AI service is unavailable

Confirm the backend terminal is still running, then open http://127.0.0.1:8000/docs.

### No module named ...

Ensure VS Code uses .venv as its interpreter, then reinstall packages:

    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

### PDF cannot be read

Use a text-based PDF. Image-only/scanned documents need OCR before analysis.

## License

No license has been selected yet. Add a LICENSE file before publishing if you want others to use, modify, or distribute this project.
