from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_upload_resume_requires_authentication() -> None:
    response = client.post(
        "/resumes/upload",
        files={"file": ("sample.txt", b"Education\nSkills\nProjects\n", "text/plain")},
    )

    assert response.status_code == 401
