from app.analyzer import analyze_resume


def _assert(cond: bool, msg: str):
    if not cond:
        raise AssertionError(msg)

def run():
    print("Running analyzer sanity checks...")

    sample = """
    Education
    B.S. Computer Science

    Skills
    Python, SQL, React

    Projects
    Built a resume analyzer and improved load times by 30%.
    """

    result = analyze_resume(sample, target_role="software", job_description="python sql react")
    print("Result:", result)

    _assert(isinstance(result.get("score"), int), "score should be an int")
    _assert(len(result.get("strengths", [])) >= 1, "should have at least one strength")
    _assert(len(result.get("suggestions", [])) >= 1, "should have at least one suggestion")

    print("All checks passed.")


if __name__ == "__main__":
    run()












