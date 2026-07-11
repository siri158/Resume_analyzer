from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

print('GET /health ->', client.get('/health').status_code, client.get('/health').json())

r = client.get('/docs')
print('GET /docs ->', r.status_code)
print(r.text[:500])
