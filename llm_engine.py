from typing import List

def infer_implicit_skills(resume_text: str) -> List[str]:
    """
    Simulated LLM-based implicit skill inference.
    """

    resume_text = resume_text.lower()
    inferred_skills = set()

    if "dashboard" in resume_text:
        inferred_skills.update(["data visualization", "business intelligence"])

    if "sql" in resume_text:
        inferred_skills.update(["sql optimization", "database querying"])

    if "model" in resume_text:
        inferred_skills.update(["machine learning", "model training"])

    if "deploy" in resume_text:
        inferred_skills.update(["model deployment", "mlops"])

    if "api" in resume_text:
        inferred_skills.update(["api development", "backend integration"])

    return list(inferred_skills)
