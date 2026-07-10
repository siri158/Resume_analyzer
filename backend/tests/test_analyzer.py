from app.analyzer import analyze_resume


def test_basic_analysis():
    sample = """
    Education
    B.S. Computer Science

    Skills
    Python, SQL, React

    Projects
    Built a resume analyzer and improved load times by 30%.
    """
    result = analyze_resume(sample, target_role="software", job_description="python sql react")
    assert isinstance(result["score"], int)
    assert len(result["strengths"]) >= 1
    assert len(result["suggestions"]) >= 1
