"""Evidence retrieval and grounded local-LLM feedback for TalentOS."""

from __future__ import annotations

import re
from typing import Any

from llm_engine import generate_grounded_brief, ollama_status


def retrieve_resume_evidence(
    resume_text: str,
    query_skills: list[str],
    limit: int = 5,
) -> list[dict[str, Any]]:
    """Return the resume sentences that best support the target role."""

    skills = {
        str(skill).lower().strip()
        for skill in query_skills
        if str(skill).strip()
    }

    sentences = [
        re.sub(r"\s+", " ", sentence).strip()
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", resume_text)
        if len(sentence.strip()) >= 35
    ]

    scored: list[tuple[int, str]] = []

    for sentence in sentences:
        normalized = sentence.lower()
        matched = [
            skill
            for skill in skills
            if skill in normalized
        ]

        if matched:
            scored.append(
                (
                    len(matched) * 100 + min(len(sentence), 250) // 25,
                    sentence,
                )
            )

    return [
        {
            "source": "Resume",
            "text": sentence[:500],
            "relevance": round(score / 100, 2),
        }
        for score, sentence in sorted(
            scored,
            reverse=True,
        )[:limit]
    ]


def build_rag_context(
    resume_text: str,
    job_description: str,
    result: dict[str, Any],
) -> dict[str, Any]:
    """Build a small, auditable context window for Ollama."""

    job_skills = result.get("job_skills", [])
    evidence = retrieve_resume_evidence(
        resume_text,
        job_skills,
    )

    return {
        "role_requirements": job_description[:3500],
        "resume_evidence": evidence,
        "matched_skills": result.get("matched_skills", [])[:20],
        "missing_skills": result.get("missing_skills", [])[:20],
        "compatibility_score": result.get(
            "compatibility_score",
            0,
        ),
        "semantic_score": result.get(
            "semantic_score",
            0,
        ),
    }


def generate_resume_feedback(
    resume_skills: list[str],
    jd_skills: list[str],
    predicted_domain: str = "General",
    compatibility_score: float | None = None,
    matched_skills: list[str] | None = None,
    missing_skills: list[str] | None = None,
    resume_text: str = "",
    job_description: str = "",
    analysis_result: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Combine deterministic feedback with optional grounded Ollama feedback."""

    resume_set = {str(skill).lower() for skill in resume_skills}
    jd_set = {str(skill).lower() for skill in jd_skills}
    matched = sorted(matched_skills or (resume_set & jd_set))
    missing = sorted(missing_skills or (jd_set - resume_set))
    score = float(compatibility_score or 0)

    if score >= 85:
        verdict = "Excellent alignment"
    elif score >= 70:
        verdict = "Strong alignment"
    elif score >= 55:
        verdict = "Moderate alignment"
    elif score >= 40:
        verdict = "Needs improvement"
    else:
        verdict = "Low alignment"

    recommendations = [
        (
            "Prioritize evidence for "
            + ", ".join(missing[:5])
            + " if you genuinely have that experience."
        )
        if missing
        else "Keep the strongest role-relevant evidence near your recent experience.",
        (
            "Use measurable outcomes in experience and project bullets "
            "(accuracy, latency, cost, scale, users, revenue, or time saved)."
        ),
        (
            "Avoid keyword stuffing. Every claimed skill should be supported "
            "by a project, work example, certification, or outcome."
        ),
    ]

    feedback: dict[str, Any] = {
        "summary": (
            f"{verdict}. The resume aligns to the {predicted_domain} "
            f"profile with a compatibility score of {score:.0f}/100."
        ),
        "verdict": verdict,
        "strengths": matched[:10],
        "skill_gaps": missing[:10],
        "recommendations": recommendations,
        "ai_mode": "rules_fallback",
        "retrieved_evidence": [],
        "ai_brief": None,
    }

    if not (
        resume_text
        and job_description
        and analysis_result is not None
    ):
        return feedback

    context = build_rag_context(
        resume_text,
        job_description,
        analysis_result,
    )
    feedback["retrieved_evidence"] = context["resume_evidence"]

    status = ollama_status()
    feedback["ollama"] = status

    if not status["model_ready"]:
        return feedback

    brief = generate_grounded_brief(context)

    if brief:
        feedback["ai_mode"] = "ollama_rag"
        feedback["ai_brief"] = brief
        feedback["summary"] = (
            brief["candidate_summary"]
            or feedback["summary"]
        )

    return feedback
