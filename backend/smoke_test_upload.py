from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
response = client.post(
    '/resumes/upload',
    files={'file': ('sample.txt', b'Education\\nSkills\\nProjects\\nExperience\\nPython React SQL', 'text/plain')},
)
print(response.status_code)
print(response.text)
