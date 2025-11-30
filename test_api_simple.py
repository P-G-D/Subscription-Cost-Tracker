"""Simple API test using requests"""
import requests
import json

BASE_URL = "http://localhost:8000"

print("="*60)
print("TESTING SUBSCRIPTION TRACKER API")
print("="*60)

# Test 1: Health check
print("\n1. Health check...")
try:
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
except Exception as e:
    print(f"✗ Error: {e}")
    print("Make sure the server is running: uvicorn app.main:app --reload")
    exit(1)

# Test 2: Create subscription
print("\n2. Creating subscription...")
subscription_data = {
    "name": "Netflix",
    "price": 199.0,
    "interval_value": 1,
    "interval_unit": "months",
    "category": "streaming",
    "currency": "INR",
    "tax_rate": 18.0
}
response = requests.post(f"{BASE_URL}/api/subscriptions/", json=subscription_data)
print(f"Status: {response.status_code}")
if response.status_code == 200:
    sub = response.json()
    print(f"✓ Created: {sub['name']} (ID: {sub['id']})")
    subscription_id = sub['id']
else:
    print(f"✗ Error: {response.text}")
    subscription_id = 1  # Try with ID 1 anyway

# Test 3: Create pause period
print("\n3. Creating pause period...")
pause_data = {
    "subscription_id": subscription_id,
    "start_date": "2024-02-01T00:00:00",
    "end_date": "2024-02-29T23:59:59"
}
print(f"Sending: {json.dumps(pause_data, indent=2)}")
response = requests.post(f"{BASE_URL}/api/pause-periods/", json=pause_data)
print(f"Status: {response.status_code}")
if response.status_code == 200:
    pause = response.json()
    print(f"✓ Created pause period (ID: {pause['id']})")
else:
    print(f"✗ Error Response:")
    try:
        error_detail = response.json()
        print(json.dumps(error_detail, indent=2))
    except:
        print(response.text)

# Test 4: Create transaction
print("\n4. Creating transaction...")
transaction_data = {
    "subscription_id": subscription_id,
    "date": "2024-01-15T10:30:00",
    "amount": 199.0
}
response = requests.post(f"{BASE_URL}/api/transactions/", json=transaction_data)
print(f"Status: {response.status_code}")
if response.status_code == 200:
    trans = response.json()
    print(f"✓ Created transaction (ID: {trans['id']})")
else:
    print(f"✗ Error: {response.text}")

# Test 5: Get analytics
print("\n5. Getting analytics...")
response = requests.get(f"{BASE_URL}/api/analytics/totals")
print(f"Status: {response.status_code}")
if response.status_code == 200:
    totals = response.json()
    print(f"✓ Totals: {json.dumps(totals, indent=2)}")
else:
    print(f"✗ Error: {response.text}")

print("\n" + "="*60)
print("TESTS COMPLETE")
print("="*60)
