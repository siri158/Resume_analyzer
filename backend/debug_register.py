from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
resp = client.post('/auth/register', json={'email': 'debug@example.com', 'password': 'password123', 'full_name': 'Debug User'})
print('STATUS:', resp.status_code)
try:
    print('JSON:', resp.json())
except Exception:
    print('TEXT:', resp.text)
