from __future__ import annotations

from typing import Any


# ============================================================
# SENTENCE FORMATTER
# ============================================================

def _sentence(
    items: list[str],
    limit: int = 5
) -> str:

    items = [
        str(x)
        for x in items[:limit]
    ]

    if not items:

        return "none"

    if len(items) == 1:

        return items[0]

    if len(items) == 2:

        return (
            f"{items[0]} "
            f"and {items[1]}"
        )

    return (
        ", ".join(items[:-1])
        +
        f", and {items[-1]}"
    )


# ============================================================
# RESUME FEEDBACK ENGINE
# ============================================================

def generate_resume_feedback(

    resume_skills: list[str],

    jd_skills: list[str],

    predicted_domain: str = "General",

    compatibility_score:
        float | None = None,

    matched_skills:
        list[str] | None = None,

    missing_skills:
        list[str] | None = None

) -> dict[str, Any]:

    resume_set = {

        str(x).lower()

        for x in resume_skills
    }

    jd_set = {

        str(x).lower()

        for x in jd_skills
    }

    matched = sorted(

        matched_skills

        or (

            resume_set
            &
            jd_set
        )
    )

    missing = sorted(

        missing_skills

        or (

            jd_set
            -
            resume_set
        )
    )

    score = float(
        compatibility_score
        or 0
    )

    # ========================================================
    # VERDICT
    # ========================================================

    if score >= 85:

        verdict = (
            "Excellent alignment"
        )

    elif score >= 70:

        verdict = (
            "Strong alignment"
        )

    elif score >= 55:

        verdict = (
            "Moderate alignment"
        )

    elif score >= 40:

        verdict = (
            "Needs improvement"
        )

    else:

        verdict = (
            "Low alignment"
        )

    # ========================================================
    # RECOMMENDATIONS
    # ========================================================

    recommendations = []

    if missing:

        recommendations.append(

            "Prioritize evidence for "
            f"{_sentence(missing)} "
            "if you genuinely have that "
            "experience."
        )

    if matched:

        recommendations.append(

            "Keep strong evidence for "
            f"{_sentence(matched)}; "
            "place these skills near the "
            "relevant project or work bullets."
        )

    recommendations.append(

        "Use measurable outcomes in "
        "experience and project bullets "
        "(accuracy, latency, cost, scale, "
        "users, revenue, or time saved)."
    )

    recommendations.append(

        "Avoid keyword stuffing. Every "
        "claimed skill should be supported "
        "by a project, work example, "
        "certification, or demonstrable outcome."
    )

    recommendations.append(

        "Prioritize the most important "
        "skills from the job description "
        "in your Summary, Skills and "
        "Experience sections."
    )

    # ========================================================
    # SUMMARY
    # ========================================================

    summary = (

        f"{verdict}. "

        f"The resume is semantically "
        f"aligned to the "
        f"{predicted_domain} profile "

        f"with a compatibility score "
        f"of {score:.0f}/100."
    )

    return {

        "summary":
            summary,

        "verdict":
            verdict,

        "strengths":
            matched[:10],

        "skill_gaps":
            missing[:10],

        "recommendations":
            recommendations[:5]
    }