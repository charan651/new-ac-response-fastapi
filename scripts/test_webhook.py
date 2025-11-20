import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi.testclient import TestClient
from main import app
import json

client = TestClient(app)
payload = {
  "type": "checkout.session.completed",
  "data": {"object": {"id": "sess_test", "payment_intent": "pi_test", "amount_total": 2000, "currency": "usd", "payment_status": "paid", "customer_details": {"email": "a@b.c"}, "metadata": {"request_id": "1"}}}
}
resp = client.post('/payments/webhook', json=payload)
print('status', resp.status_code)
try:
    print(resp.json())
except Exception:
    print(resp.text)
