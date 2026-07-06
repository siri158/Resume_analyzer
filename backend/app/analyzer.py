import re
from collections import Counter


ACTION_VERBS = {
    "achieved",
    "built",
    "created",
    "designed",
    "developed",
    "improved",
    "implemented",
    "increased",
    "led",
    "managed",
    "optimized",
    "reduced",
}

EXPECTED_SECTIONS = ("education", "experience", "projects", "skills")
ROLE_KEYWORDS = {
    "software": {"api", "backend", "frontend", "react", "python", "sql", "testing", "deployment", "git"},
    "data": {"python", "sql", "dashboard", "analytics", "model", "statistics", "excel", "visualization"},
    "design": {"figma", "prototype", "research", "wireframe", "accessibility", "user", "interface", "portfolio"},
    "marketing": {"campaign", "seo", "content", "analytics", "brand", "conversion", "social", "email"},
}


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z][a-zA-Z+#.]{2,}", text.lower())


def _important_terms(text: str) -> list[str]:
    ignored = {
        "and",
        "are",
        "for",
        "the",
        "with",
        "you",
        "your",
        "from",
        "that",
        "this",
        "will",
        "role",
        "team",
        "work",
        "using",
        "skills",
        "experience",
    }
    counts = Counter(token for token in _tokenize(text) if token not in ignored)
    return [term for term, _ in counts.most_common(12)]


def analyze_resume(content: str, target_role: str | None = None, job_description: str | None = None) -> dict[str, object]:
    text = content.lower()
    words = _tokenize(content)
    word_count = len(words)
    score = 45
    strengths: list[str] = []
    suggestions: list[str] = []

    present_sections = [section for section in EXPECTED_SECTIONS if section in text]
    score += len(present_sections) * 7
    if len(present_sections) >= 3:
        strengths.append("Your resume includes core student resume sections.")
    else:
        missing = ", ".join(section.title() for section in EXPECTED_SECTIONS if section not in present_sections)
        suggestions.append(f"Add clear sections for {missing}.")

    if 300 <= word_count <= 800:
        score += 15
        strengths.append("The resume length is appropriate for a student profile.")
    elif word_count < 300:
        suggestions.append("Add more detail about projects, coursework, internships, leadership, and measurable outcomes.")
    else:
        suggestions.append("Trim older or less relevant details so recruiters can scan it quickly.")

    has_metrics = bool(re.search(r"\b\d+(\.\d+)?%?\b", content))
    if has_metrics:
        score += 12
        strengths.append("You use numbers, which makes achievements more credible.")
    else:
        suggestions.append("Include measurable results such as percentages, counts, rankings, users, or time saved.")

    action_verb_hits = sorted({verb for verb in ACTION_VERBS if verb in text})
    if len(action_verb_hits) >= 4:
        score += 10
        strengths.append("Your bullet points use strong action verbs.")
    else:
        suggestions.append("Start more bullets with action verbs like Built, Improved, Led, Optimized, or Implemented.")

    if "github" in text or "linkedin" in text or "portfolio" in text:
        score += 8
        strengths.append("You include professional links for reviewers to explore your work.")
    else:
        suggestions.append("Add LinkedIn, GitHub, or portfolio links near your contact information.")

    if "objective" in text and "summary" not in text:
        suggestions.append("Replace a generic objective with a focused 2-3 line profile summary.")

    role_text = (target_role or "").strip().lower()
    role_keywords = set()
    for role, keywords in ROLE_KEYWORDS.items():
        if role in role_text:
            role_keywords.update(keywords)
    if role_keywords:
        matched_keywords = sorted(keyword for keyword in role_keywords if keyword in text)
        if len(matched_keywords) >= 4:
            score += 8
            strengths.append(f"Your resume contains role-relevant keywords: {', '.join(matched_keywords[:6])}.")
        else:
            missing_keywords = sorted(role_keywords - set(matched_keywords))
            suggestions.append(f"Add more {target_role} keywords where truthful, such as {', '.join(missing_keywords[:5])}.")

    if job_description:
        jd_terms = _important_terms(job_description)
        matched_terms = [term for term in jd_terms if term in text]
        missing_terms = [term for term in jd_terms if term not in text]
        if len(jd_terms) >= 4 and len(matched_terms) / len(jd_terms) >= 0.45:
            score += 7
            strengths.append("Your resume already mirrors several important terms from the job description.")
        if missing_terms:
            suggestions.append(f"Consider weaving in job-description terms you can honestly support: {', '.join(missing_terms[:6])}.")

    if not suggestions:
        suggestions.append("Tailor keywords and project order for each role before applying.")

    if word_count < 150:
        score = min(score, 72)
    elif word_count < 300:
        score = min(score, 82)

    return {
        "score": max(0, min(score, 100)),
        "strengths": strengths or ["Your resume has a usable foundation for review."],
        "suggestions": suggestions,
    }
