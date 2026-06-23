from fastapi.testclient import TestClient
import sys
import os

sys.path.insert(0, os.path.abspath('/Users/mikey/Desktop/ai-kubernetes-agent/backend'))
from main import app

client = TestClient(app)

response = client.post("/investigate")
print("Status Code:", response.status_code)
print("Response JSON:")
import json
print(json.dumps(response.json(), indent=2))
