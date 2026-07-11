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

# Role -> recommended skills for feature 11
ROLE_SKILLS = {
    "data analyst": ["Excel", "Power BI", "SQL", "Tableau", "Python"],
    "data scientist": ["Python", "R", "Pandas", "scikit-learn", "SQL"],
    "ml engineer": ["TensorFlow", "PyTorch", "Docker", "AWS", "Kubernetes"],
    "software engineer": ["Python", "Java", "Git", "SQL", "Docker"],
    "frontend developer": ["JavaScript", "React", "CSS", "TypeScript", "Vite"],
}


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z][a-zA-Z+#.]{2,}", text.lower())


def _has_contact(text: str) -> bool:
    email = re.search(r"\b[\w.\-+]+@[\w.\-]+\.[a-zA-Z]{2,}\b", text)
    phone = re.search(r"\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b", text)
    return bool(email or phone)


def _detect_gpa(text: str) -> float | None:
    m = re.search(r"\b(gpa)[:\s]*([0-4](?:\.\d{1,2})?)\b", text)
    if m:
        try:
            return float(m.group(2))
        except Exception:
            return None
    return None


def _count_bullets(text: str) -> int:
    return len(re.findall(r"^\s*[-*\u2022]|^\s*\d+\.", text, flags=re.MULTILINE))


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

    # Contact info check
    if _has_contact(content):
        score += 6
        strengths.append("Contact info present (email or phone). Make it easy to reach you.")
    else:
        suggestions.append("Add a professional email and phone number near the top of your resume.")

    # GPA guidance for students
    gpa = _detect_gpa(text)
    if gpa is not None:
        if gpa >= 3.5:
            score += 5
            strengths.append(f"Strong GPA ({gpa}) listed — this helps for early-career roles.")
        else:
            suggestions.append("If your GPA is below 3.5, consider emphasizing relevant coursework, projects, or skills instead of the GPA.")

    # Bullet point usage
    bullets = _count_bullets(content)
    if bullets >= 3:
        score += 5
        strengths.append("Good use of bullet points for achievements and responsibilities.")
    else:
        suggestions.append("Use 3–6 concise bullet points per experience or project focused on outcomes and tools used.")

    # Skills section density
    skills_count = 0
    m = re.search(r"skills[:\n\r]+([\s\S]{0,300})", text)
    if m:
        entries = [s.strip() for s in re.split(r"[;,\n]\s*", m.group(1)) if s.strip()]
        skills_count = len(entries)
    if skills_count >= 5:
        score += 4
        strengths.append(f"Skills section lists {skills_count} items — recruiters can quickly scan your tooling.")
    elif skills_count > 0:
        suggestions.append("Expand your `Skills` section with a short, comma-separated list of relevant tools and languages.")

    # Project links and portfolios
    if re.search(r"github\.com|portfolio|dribbble|behance|figma", text):
        score += 4
        strengths.append("Project links or portfolio references included — great for demonstrating work.")
    else:
        suggestions.append("Link to your GitHub, portfolio, or deployed projects so reviewers can see your work.")

    # ATS and formatting tips
    if "objective" in text and "summary" not in text:
        suggestions.append("Replace a generic objective with a focused 2-3 line profile summary.")
    # Encourage quantification
    has_metrics = bool(re.search(r"\b\d+(\.\d+)?%?\b", content))
    if not has_metrics:
        suggestions.append("When possible, quantify impact (e.g., reduced load time by 30%, increased engagement by 2x).")

    if not suggestions:
        suggestions.append("Tailor keywords and project order for each role before applying.")

    if word_count < 150:
        score = min(score, 72)
    elif word_count < 300:
        score = min(score, 82)

    # Recommended skills based on selected role (feature 11)
    recommended_skills: list[str] = []
    if target_role:
        key = target_role.strip().lower()
        if key in ROLE_SKILLS:
            recommended_skills = ROLE_SKILLS[key]

    # Generate interview questions (feature 13)
    interview_questions = _generate_interview_questions(content, target_role)

    return {
        "score": max(0, min(score, 100)),
        "strengths": strengths or ["Your resume has a usable foundation for review."],
        "suggestions": suggestions,
        "examples": [],
        "recommended_skills": recommended_skills,
        "interview_questions": interview_questions,
    }


def _generate_examples(suggestions: list[str], content: str) -> list[str]:
    examples: list[str] = []
    # Derive a few contextual snippets from the content to make examples specific
    # Pull first project lines and skills list if present
    proj_match = re.search(r"projects[\s\S]{0,300}", content.lower())
    skills_match = re.search(r"skills[:\n\r]+([\s\S]{0,200})", content.lower())
    first_project = None
    if proj_match:
        lines = proj_match.group(0).splitlines()
        for ln in lines[1:6]:
            ln = ln.strip()
            if ln:
                first_project = ln
                break
    skills_list = []
    if skills_match:
        skills_list = [s.strip() for s in re.split(r"[;,\n]", skills_match.group(1)) if s.strip()][:6]

    for s in suggestions[:6]:
        low = s.lower()
        if "action verb" in low or "start more bullets" in low:
            if first_project:
                examples.append(f"• {first_project.split('. ')[0]}. (Start with an action verb, e.g. 'Built' or 'Improved')")
            else:
                examples.append("• Built a feature that improved X by Y% using Python and SQL.")
        elif "quantif" in low or "numbers" in low or "measure" in low:
            examples.append("• Improved page load time by 30% by optimizing image delivery and caching.")
        elif "skills" in low:
            if skills_list:
                examples.append("Skills: " + ", ".join(skills_list))
            else:
                examples.append("Skills: Python, React, SQL, Git, REST APIs")
        elif "portfolio" in low or "github" in low:
            examples.append("Add a project link: https://github.com/yourname/your-project (include short README and demo)")
        elif "gpa" in low:
            examples.append("GPA: 3.8/4.0 — include only if >= 3.5, otherwise emphasize relevant coursework and projects.")
        elif "keywords" in low or "role-relevant" in low or "add more" in low:
            if skills_list:
                examples.append(f"Weave keywords into bullets, e.g. 'Built REST APIs using {skills_list[0]} and {skills_list[1]}'")
            else:
                examples.append("Weave role keywords into bullets where truthful, e.g. 'Built backend services using Python and SQL.'")
        else:
            examples.append(s)
    return examples


def _generate_interview_questions(content: str, target_role: str | None) -> list[str]:
    """Generate a short list of interview questions based on resume content and role."""
    questions: list[str] = []
    # Basic project and design questions
    questions.append("Explain your Resume Analyzer project.")
    questions.append("Why did you choose the technologies used in your projects?")

    # Role-specific questions
    role = (target_role or "").strip().lower()
    if "data analyst" in role or "data" in role:
        questions += [
            "Describe a data analysis project you led and the tools you used.",
            "How do you validate the quality of your data and findings?",
        ]
    elif "ml" in role or "machine" in role:
        questions += [
            "Explain how you would productionize a machine learning model.",
            "Describe the difference between training and serving inference at scale.",
        ]
    elif "front" in role or "frontend" in role:
        questions += [
            "How do you ensure accessibility in your front-end work?",
            "Explain a challenging UI you implemented and the trade-offs you made.",
        ]
    else:
        questions += [
            "Explain a technical challenge you solved in a project.",
            "How do you test and deploy your code in a team setting?",
        ]

    # Add a conceptual question if resume mentions ML or NLP keywords
    if re.search(r"tf-idf|cosine similarity|vector|embedding|nlp|machine learning", content, re.I):
        questions.append("Explain TF-IDF and cosine similarity and when you'd use them.")

    # Limit to 7 questions
    return questions[:7]
