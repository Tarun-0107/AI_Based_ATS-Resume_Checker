from __future__ import annotations

import ast
import re
import string
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pdfplumber
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors


# ============================================================
# ============================================================
# CURATED TECHNICAL SKILLS
# ============================================================

CURATED_SKILLS = [

    "python",
    "java",
    "javascript",
    "typescript",
    "c++",
    "c#",
    "go",
    "r",

    "sql",
    "mysql",
    "postgresql",
    "mongodb",
    "oracle",
    "redis",

    "pandas",
    "numpy",
    "scikit-learn",
    "sklearn",

    "tensorflow",
    "pytorch",
    "keras",
    "xgboost",
    "lightgbm",

    "machine learning",
    "deep learning",
    "artificial intelligence",

    "natural language processing",
    "nlp",
    "computer vision",

    "generative ai",
    "genai",

    "large language models",
    "llm",

    "rag",
    "retrieval augmented generation",

    "prompt engineering",

    "langchain",
    "langgraph",
    "llamaindex",

    "hugging face",
    "huggingface",

    "openai",
    "anthropic",
    "azure openai",
    "gemini",

    "aws",
    "azure",
    "gcp",

    "docker",
    "kubernetes",
    "terraform",

    "git",
    "github",
    "gitlab",

    "fastapi",
    "flask",
    "django",

    "react",
    "node.js",
    "nodejs",

    "html",
    "css",

    "rest api",
    "restful api",
    "graphql",

    "microservices",

    "linux",

    "spark",
    "hadoop",
    "airflow",
    "dbt",
    "snowflake",
    "databricks",

    "power bi",
    "tableau",
    "excel",

    "data analysis",
    "data analytics",
    "data visualization",

    "statistics",
    "scipy",
    "matplotlib",
    "seaborn",
    "streamlit",

    "faiss",
    "pinecone",
    "qdrant",
    "milvus",
    "chromadb",
    "pgvector",

    "elasticsearch",

    "ci/cd",
    "mlops",

    "model deployment",

    "api development",
    "backend development",
    "frontend development",

    "azure document intelligence",
    "aws textract",
    "llamaparse",

    "autogen",
    "crewai",

    "vector database",
    "embeddings",

    "sentence transformers",
    "transformers",

    "spacy",
    "nltk",
]


# ============================================================
# SYNONYMS
# ============================================================

SYNONYMS = {

    "py":
        "python",

    "ml":
        "machine learning",

    "dl":
        "deep learning",

    "nlp":
        "natural language processing",

    "powerbi":
        "power bi",

    "sklearn":
        "scikit-learn",

    "node":
        "node.js",

    "nodejs":
        "node.js",

    "llm":
        "large language models",

    "gen ai":
        "generative ai",

    "genai":
        "generative ai",

    "postgres":
        "postgresql",

    "rest":
        "rest api",

    "structured query language":
        "sql",

    "ms excel":
        "excel",

    "advanced excel":
        "excel",

    "huggingface":
        "hugging face",
}


SKILL_VOCAB = sorted(

    set(CURATED_SKILLS)
    | set(SYNONYMS.values()),

    key=len,

    reverse=True
)


# ============================================================
# TEXT NORMALIZATION
# ============================================================

def normalize_text(
    text: str
) -> str:

    text = str(
        text or ""
    ).lower()

    text = (
        text
        .replace("–", "-")
        .replace("—", "-")
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ============================================================
# SKILL NORMALIZATION
# ============================================================

def normalize_skill(
    skill: str
) -> str:

    s = normalize_text(
        skill
    )

    s = s.translate(
        str.maketrans(
            "",
            "",
            string.punctuation.replace(
                "+",
                ""
            ).replace(
                "#",
                ""
            )
        )
    )

    s = re.sub(
        r"\s+",
        " ",
        s
    ).strip()

    return SYNONYMS.get(
        s,
        s
    )


# ============================================================
# FLATTEN DATASET VALUES
# ============================================================

def flatten_list(
    value: Any
) -> list[str]:

    if isinstance(
        value,
        list
    ):

        result = []

        for item in value:

            result.extend(
                flatten_list(item)
            )

        return result

    if value is None:

        return []

    return [
        str(value)
    ]


# ============================================================
# PDF EXTRACTION
# ============================================================

def extract_text_from_pdf(
    pdf_path: str | Path
) -> str:

    chunks = []

    try:

        with pdfplumber.open(
            str(pdf_path)
        ) as pdf:

            for page in pdf.pages:

                chunks.append(
                    page.extract_text() or ""
                )

    except Exception as exc:

        raise ValueError(
            f"Unable to read PDF: {exc}"
        ) from exc

    text = "\n".join(
        chunks
    ).strip()

    if len(text) < 30:

        raise ValueError(

            "The PDF contains too little "
            "selectable text. Please upload "
            "a text-based PDF rather than "
            "a scanned image."
        )

    return text


# ============================================================
# SKILL EXTRACTION
# ============================================================

def extract_skills(
    text: str,
    vocabulary: list[str] | None = None
) -> list[str]:

    normalized = normalize_text(
        text
    )

    vocab = (
        vocabulary
        or SKILL_VOCAB
    )

    found = set()

    for skill in vocab:

        pattern = re.escape(
            skill
        )

        if re.search(
            rf"(?<![a-z0-9]){pattern}(?![a-z0-9])",
            normalized
        ):

            found.add(
                normalize_skill(skill)
            )

    return sorted(
        found
    )


# ============================================================
# JOB SKILLS
# ============================================================

def extract_job_skills(
    text: str
) -> list[str]:

    return extract_skills(
        text
    )


# ============================================================
# DATASET SKILLS
# ============================================================

def _dataset_skills(
    df: pd.DataFrame
) -> set[str]:

    found = set(
        CURATED_SKILLS
    )

    for _, row in df.iterrows():

        for col in (
            "skills",
            "related_skills_in_job"
        ):

            if (
                col not in df.columns
                or pd.isna(row[col])
            ):

                continue

            raw = row[col]

            values = []

            if isinstance(
                raw,
                str
            ):

                try:

                    values = flatten_list(
                        ast.literal_eval(raw)
                    )

                except Exception:

                    values = [
                        x.strip()
                        for x in raw.split(",")
                    ]

            else:

                values = flatten_list(
                    raw
                )

            for value in values:

                skill = normalize_skill(
                    value
                )

                if (
                    skill in SKILL_VOCAB
                    or skill in CURATED_SKILLS
                ):

                    found.add(
                        skill
                    )

    return found


# ============================================================
# ATS OPTIMIZER
# ============================================================

class ATSOptimizer:

    def __init__(
        self,
        model_name: str =
            "tfidf-skill-index"
    ):

        self.model_name = model_name

        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english"
        )

        self.unique_skills = []

        self.resume_vectors = None

        self.resume_ids = []

        self.neighbor_index: NearestNeighbors | None = None

        self.cluster_labels = {}

        self.kmeans = None

        self.talent_map: list[dict[str, Any]] = []


    # ========================================================
    # PREPARE DATA
    # ========================================================

    def prepare_data(
        self,
        resume_df: pd.DataFrame
    ) -> None:

        all_skills = set(
            CURATED_SKILLS
        )

        resume_texts = []

        self.resume_ids = []

        for idx, row in resume_df.iterrows():

            skills_raw = []

            for col in (
                "skills",
                "related_skills_in_job"
            ):

                if (
                    col not in resume_df.columns
                    or pd.isna(row[col])
                ):

                    continue

                raw = row[col]

                if isinstance(
                    raw,
                    str
                ):

                    try:

                        skills_raw.extend(
                            flatten_list(
                                ast.literal_eval(raw)
                            )
                        )

                    except Exception:

                        skills_raw.extend(
                            [
                                x.strip()
                                for x in raw.split(",")
                            ]
                        )

                else:

                    skills_raw.extend(
                        flatten_list(raw)
                    )

            skills_norm = [

                normalize_skill(s)

                for s in skills_raw

                if str(s).strip()
            ]

            filtered = [

                s
                for s in skills_norm
                if s
            ]

            all_skills.update(
                filtered
            )

            resume_texts.append(
                " ".join(filtered)
            )

            self.resume_ids.append(
                int(idx)
                if isinstance(
                    idx,
                    (int, np.integer)
                )
                else len(
                    self.resume_ids
                )
            )

        self.unique_skills = sorted(
            all_skills,
            key=len,
            reverse=True
        )

        embeddings = self.vectorizer.fit_transform(
            resume_texts
        ).toarray().astype(
            "float32"
        )

        self.resume_vectors = embeddings

        # Cosine distance on normalized embeddings is equivalent to the
        # previous inner-product search, without a platform-specific native
        # dependency that can fail during Windows process startup.
        self.neighbor_index = NearestNeighbors(
            metric="cosine",
            algorithm="brute"
        )

        self.neighbor_index.fit(
            embeddings
        )

        # Keep a compact, non-sensitive projection for the product's talent
        # landscape.  It is derived from the same embeddings used for search.
        if len(embeddings) >= 3:

            coordinates = PCA(
                n_components=3,
                random_state=42
            ).fit_transform(embeddings)

            self.talent_map = [
                {
                    "resume_id": self.resume_ids[position],
                    "x": round(float(point[0]), 4),
                    "y": round(float(point[1]), 4),
                    "z": round(float(point[2]), 4),
                }
                for position, point in enumerate(coordinates)
            ]

        else:

            self.talent_map = []


    # ========================================================
    # CLUSTER RESUMES
    # ========================================================

    def cluster_resumes(
        self,
        n_clusters: int = 6
    ) -> None:

        if self.resume_vectors is None:

            raise RuntimeError(
                "prepare_data() must be called "
                "before clustering"
            )

        k = min(

            max(
                2,
                n_clusters
            ),

            len(
                self.resume_vectors
            )
        )

        self.kmeans = KMeans(

            n_clusters=k,

            random_state=42,

            n_init=10
        )

        labels = self.kmeans.fit_predict(
            self.resume_vectors
        )

        self.cluster_labels = {}

        for idx, label in enumerate(
            labels
        ):

            self.cluster_labels.setdefault(
                int(label),
                []
            ).append(
                self.resume_ids[idx]
            )

        cluster_by_resume = {
            resume_id: cluster + 1
            for cluster, resume_ids in self.cluster_labels.items()
            for resume_id in resume_ids
        }

        for point in self.talent_map:

            point["cluster"] = cluster_by_resume.get(
                point["resume_id"],
                0
            )


    # ========================================================
    # SEMANTIC SCORE
    # ========================================================

    def _semantic_score(
        self,
        resume_text: str,
        jd_text: str
    ) -> float:

        vecs = self.vectorizer.transform(
            [
                resume_text,
                jd_text
            ]
        ).toarray().astype(
            "float32"
        )

        score = float(
            np.dot(
                vecs[0],
                vecs[1]
            )
            * 100
        )

        return float(
            np.clip(
                score,
                0,
                100
            )
        )


    # ========================================================
    # PROCESS RESUME
    # ========================================================

    def process_resume(
        self,
        resume_text: str,
        jd_text: str,
        top_k: int = 5
    ) -> dict[str, Any]:

        resume_text = normalize_text(
            resume_text
        )

        jd_text = normalize_text(
            jd_text
        )

        # ----------------------------------------------------
        # EXTRACT SKILLS
        # ----------------------------------------------------

        resume_skills = extract_skills(

            resume_text,

            self.unique_skills
        )

        jd_skills = extract_job_skills(
            jd_text
        )

        resume_set = set(
            resume_skills
        )

        jd_set = set(
            jd_skills
        )

        # ----------------------------------------------------
        # MATCHED / MISSING
        # ----------------------------------------------------

        matched = sorted(
            resume_set & jd_set
        )

        missing = sorted(
            jd_set - resume_set
        )

        # ----------------------------------------------------
        # SKILL COVERAGE
        # ----------------------------------------------------

        if jd_set:

            skill_coverage = (

                len(matched)
                /
                len(jd_set)
                *
                100
            )

        else:

            skill_coverage = 0.0

        # ----------------------------------------------------
        # SEMANTIC SCORE
        # ----------------------------------------------------

        semantic = self._semantic_score(

            resume_text,

            jd_text
        )

        # ----------------------------------------------------
        # FINAL COMPATIBILITY
        # ----------------------------------------------------

        if jd_set:

            compatibility = (

                0.65
                *
                skill_coverage

                +

                0.35
                *
                semantic
            )

        else:

            compatibility = semantic

        # ----------------------------------------------------
        # SIMILAR RESUME SEARCH
        # ----------------------------------------------------

        query_text = (

            " ".join(
                resume_skills
            )

            + " "

            + resume_text[:5000]
        )

        query_vector = self.vectorizer.transform(
            [query_text]
        ).toarray().astype(
            "float32"
        )

        top_k = max(
            1,
            min(
                int(top_k),
                len(self.resume_ids)
            )
        )

        if self.neighbor_index is None:

            raise RuntimeError(
                "prepare_data() must be called before search"
            )

        distances, indices = self.neighbor_index.kneighbors(
            query_vector,
            n_neighbors=top_k
        )

        scores = 1 - distances

        ranked = []

        for rank, (
            idx,
            score
        ) in enumerate(

            zip(
                indices[0],
                scores[0]
            ),

            start=1
        ):

            ranked.append({

                "rank":
                    rank,

                "resume_id":
                    self.resume_ids[
                        int(idx)
                    ],

                "similarity_score":
                    round(
                        float(score),
                        4
                    )
            })

        # ----------------------------------------------------
        # DOMAIN
        # ----------------------------------------------------

        predicted_domain = "General"

        if (
            self.kmeans is not None
            and len(query_vector)
        ):

            cluster = int(
                self.kmeans.predict(
                    query_vector
                )[0]
            )

            predicted_domain = (
                f"Cluster-{cluster + 1}"
            )

        # ----------------------------------------------------
        # RESULT
        # ----------------------------------------------------

        return {

            "resume_skills":
                resume_skills,

            "job_skills":
                jd_skills,

            "matched_skills":
                matched,

            "missing_skills":
                missing,

            "skill_coverage":
                round(
                    skill_coverage,
                    2
                ),

            "semantic_score":
                round(
                    semantic,
                    2
                ),

            "compatibility_score":
                round(
                    float(
                        np.clip(
                            compatibility,
                            0,
                            100
                        )
                    ),
                    2
                ),

            "ranked_resumes":
                ranked,

            "predicted_domain":
                predicted_domain,

            "resume_characters":
                len(resume_text),

            "job_characters":
                len(jd_text)
        }
