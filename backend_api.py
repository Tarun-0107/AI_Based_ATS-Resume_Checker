from __future__ import annotations

import os
import sqlite3
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from ats_core import ATSOptimizer, extract_text_from_pdf
from llm_engine import ollama_status
from rag_engine import generate_resume_feedback


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = Path(
    os.getenv(
        "ATS_DATASET_PATH",
        BASE_DIR / "resume_data_new.csv"
    )
)

DB_PATH = Path(
    os.getenv(
        "ATS_DB_PATH",
        BASE_DIR / "ats_history.db"
    )
)

MAX_PDF_MB = int(
    os.getenv("MAX_PDF_MB", "10")
)

ALLOWED_ORIGINS = [
    x.strip()
    for x in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:8501,http://127.0.0.1:8501"
    ).split(",")
    if x.strip()
]


# ============================================================
# GLOBAL ATS ENGINE
# ============================================================

ats: ATSOptimizer | None = None


# ============================================================
# DATABASE
# ============================================================

def init_db() -> None:

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                username TEXT NOT NULL,

                filename TEXT NOT NULL,

                compatibility_score REAL NOT NULL,

                skill_coverage REAL NOT NULL,

                semantic_score REAL NOT NULL,

                predicted_domain TEXT NOT NULL,

                matched_count INTEGER NOT NULL,

                missing_count INTEGER NOT NULL
            )
            """
        )

        conn.commit()


# ============================================================
# SAVE ANALYSIS
# ============================================================

def save_analysis(
    username: str,
    filename: str,
    result: dict[str, Any]
) -> None:

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute(
            """
            INSERT INTO analyses (

                username,
                filename,
                compatibility_score,
                skill_coverage,
                semantic_score,
                predicted_domain,
                matched_count,
                missing_count

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,

            (
                username or "anonymous",

                filename,

                result["compatibility_score"],

                result["skill_coverage"],

                result["semantic_score"],

                result["predicted_domain"],

                len(result["matched_skills"]),

                len(result["missing_skills"]),
            )
        )

        conn.commit()


# ============================================================
# LOAD ATS ENGINE
# ============================================================

def load_engine() -> ATSOptimizer:

    if not DATASET_PATH.exists():

        raise RuntimeError(
            f"Dataset not found: {DATASET_PATH}"
        )

    print("=" * 60)

    print(
        "Starting AI ATS Intelligence Backend"
    )

    print(
        f"Loading dataset: {DATASET_PATH}"
    )

    df = pd.read_csv(
        DATASET_PATH
    )

    engine = ATSOptimizer()

    engine.prepare_data(
        df
    )

    engine.cluster_resumes(
        n_clusters=min(
            6,
            max(
                2,
                len(df)
            )
        )
    )

    print(
        f"Dataset loaded: {len(df)} records"
    )

    print(
        "ATS engine initialized successfully"
    )

    print("=" * 60)

    return engine


# ============================================================
# FASTAPI LIFESPAN
# ============================================================

@asynccontextmanager
async def lifespan(_: FastAPI):

    global ats

    init_db()

    ats = load_engine()

    yield


# ============================================================
# FASTAPI APP
# ============================================================

app = FastAPI(

    title="AI ATS Intelligence API",

    description=(
        "AI-powered resume parsing, "
        "skill extraction, semantic matching "
        "and similar-resume retrieval."
    ),

    version="2.0.0",

    lifespan=lifespan,
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(

    CORSMiddleware,

    allow_origins=ALLOWED_ORIGINS,

    allow_credentials=False,

    allow_methods=[
        "GET",
        "POST"
    ],

    allow_headers=[
        "*"
    ],
)


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():

    return {

        "service":
            "AI ATS Intelligence",

        "status":
            "online",

        "version":
            "2.0.0"
    }


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health():

    return {

        "status":
            "healthy"
            if ats is not None
            else "starting",

        "engine_loaded":
            ats is not None,

        "dataset":
            str(DATASET_PATH),

        "ollama":
            ollama_status(),
    }


# ============================================================
# STATISTICS
# ============================================================

@app.get("/stats")
def stats():

    with sqlite3.connect(DB_PATH) as conn:

        row = conn.execute(
            """
            SELECT

                COUNT(*) AS total,

                COALESCE(
                    AVG(compatibility_score),
                    0
                ) AS avg_score,

                COALESCE(
                    SUM(matched_count),
                    0
                ) AS matched

            FROM analyses
            """
        ).fetchone()

    return {

        "analyses":
            int(row[0]),

        "average_score":
            round(
                float(row[1]),
                1
            ),

        "matched_skills":
            int(row[2])
    }


# ============================================================
# TALENT LANDSCAPE
# ============================================================

@app.get("/insights/talent-landscape")
def talent_landscape():

    if ats is None:

        raise HTTPException(
            status_code=503,
            detail="ATS engine is still starting."
        )

    return {
        "items": ats.talent_map,
        "total_profiles": len(ats.resume_ids),
        "clusters": len(ats.cluster_labels),
    }


# ============================================================
# ANALYSIS HISTORY
# ============================================================

@app.get("/history")
def history(
    username: str = "anonymous",
    limit: int = 20
):

    limit = max(
        1,
        min(
            int(limit),
            100
        )
    )

    with sqlite3.connect(DB_PATH) as conn:

        conn.row_factory = sqlite3.Row

        rows = conn.execute(
            """
            SELECT

                id,
                created_at,
                filename,
                compatibility_score,
                skill_coverage,
                semantic_score,
                predicted_domain,
                matched_count,
                missing_count

            FROM analyses

            WHERE username = ?

            ORDER BY id DESC

            LIMIT ?
            """,

            (
                username,
                limit
            )
        ).fetchall()

    return {

        "items":
            [
                dict(row)
                for row in rows
            ]
    }


# ============================================================
# RESUME ANALYSIS
# ============================================================

@app.post("/match-resume")
async def match_resume(

    resume: UploadFile = File(...),

    job_description: str = Form(...),

    top_k: int = Form(5),

    username: str = Form("anonymous")
):

    # --------------------------------------------------------
    # ENGINE CHECK
    # --------------------------------------------------------

    if ats is None:

        raise HTTPException(

            status_code=503,

            detail=(
                "ATS engine is still starting. "
                "Please try again."
            )
        )

    # --------------------------------------------------------
    # FILE VALIDATION
    # --------------------------------------------------------

    if (
        not resume.filename
        or not resume.filename.lower().endswith(".pdf")
    ):

        raise HTTPException(

            status_code=415,

            detail="Only PDF resumes are supported."
        )

    # --------------------------------------------------------
    # JOB DESCRIPTION VALIDATION
    # --------------------------------------------------------

    job_description = (
        job_description
        .strip()
    )

    if len(job_description) < 80:

        raise HTTPException(

            status_code=422,

            detail=(
                "Job description is too short. "
                "Paste the complete job description."
            )
        )

    # --------------------------------------------------------
    # TOP K
    # --------------------------------------------------------

    top_k = max(
        1,
        min(
            int(top_k),
            10
        )
    )

    # --------------------------------------------------------
    # READ PDF
    # --------------------------------------------------------

    data = await resume.read()

    if not data:

        raise HTTPException(

            status_code=400,

            detail="Uploaded resume is empty."
        )

    # --------------------------------------------------------
    # FILE SIZE
    # --------------------------------------------------------

    if len(data) > MAX_PDF_MB * 1024 * 1024:

        raise HTTPException(

            status_code=413,

            detail=(
                f"Resume exceeds the "
                f"{MAX_PDF_MB} MB upload limit."
            )
        )

    temp_path: str | None = None

    try:

        # ----------------------------------------------------
        # CREATE UNIQUE TEMP PDF
        # ----------------------------------------------------

        with tempfile.NamedTemporaryFile(

            suffix=".pdf",

            delete=False,

            dir=BASE_DIR

        ) as tmp:

            tmp.write(data)

            temp_path = tmp.name

        # ----------------------------------------------------
        # EXTRACT TEXT
        # ----------------------------------------------------

        resume_text = extract_text_from_pdf(
            temp_path
        )

        # ----------------------------------------------------
        # ATS ENGINE
        # ----------------------------------------------------

        result = ats.process_resume(

            resume_text=resume_text,

            jd_text=job_description,

            top_k=top_k
        )

        # ----------------------------------------------------
        # AI FEEDBACK
        # ----------------------------------------------------

        feedback = generate_resume_feedback(

            resume_skills=
                result["resume_skills"],

            jd_skills=
                result["job_skills"],

            predicted_domain=
                result["predicted_domain"],

            compatibility_score=
                result["compatibility_score"],

            matched_skills=
                result["matched_skills"],

            missing_skills=
                result["missing_skills"],

            resume_text=
                resume_text,

            job_description=
                job_description,

            analysis_result=
                result,
        )

        # ----------------------------------------------------
        # SAVE HISTORY
        # ----------------------------------------------------

        save_analysis(

            username,

            resume.filename,

            result
        )

        # ----------------------------------------------------
        # API RESPONSE
        # ----------------------------------------------------

        return {

            "status":
                "success",

            "filename":
                resume.filename,

            "predicted_domain":
                result["predicted_domain"],

            "compatibility_score":
                result["compatibility_score"],

            "skill_coverage":
                result["skill_coverage"],

            "semantic_score":
                result["semantic_score"],

            "resume_skills":
                result["resume_skills"],

            "job_skills":
                result["job_skills"],

            "matched_skills":
                result["matched_skills"],

            "missing_skills":
                result["missing_skills"],

            "ranked_resumes":
                result["ranked_resumes"],

            "feedback":
                feedback
        }

    except ValueError as exc:

        raise HTTPException(

            status_code=422,

            detail=str(exc)

        ) from exc

    except Exception as exc:

        print(
            f"Analysis error: {exc}"
        )

        raise HTTPException(

            status_code=500,

            detail=(
                "Resume analysis failed. "
                "Check backend logs for details."
            )

        ) from exc

    finally:

        # ----------------------------------------------------
        # DELETE TEMP FILE
        # ----------------------------------------------------

        if temp_path:

            try:

                os.remove(
                    temp_path
                )

            except OSError:

                pass
