"""Comprehensive test of the subscription tracker application"""
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine
import json

# Create test client
with TestClient(app) as client:
    pass

client = TestClient(app)

# Initialize database
Base.metadata.create_all(bind=engine)

print("="*60)
print("TESTING SUBSCRIPTION TRACKER APPLICATION")
print("="*60)

# Test 1: Create a subscription
print("\n1. Testing subscription creation...")
subscription_data = {
    "name": "Netflix",
    "price": 199.0,
    "interval_value": 1,
    "interval_unit": "months",
    "category": "streaming",
    "currency": "INR",
    "tax_rate": 18.0
}
response = client.post("/api/subscriptions/", json=subscription_data)
print(f"Status: {response.status_code}")
if response.status_code == 200:
    sub = response.json()
    print(f"✓ Created subscription: {sub['name']} (ID: {sub['id']})")
    subscription_id = sub['id']
else:
    print(f"✗ Error: {response.text}")
    subscription_id = None

# Test 2: Get all subscriptions
print("\n2. Testing subscription retrieval...")
response = client.get("/api/subscriptions/")
print(f"Status: {response.status_code}")
if response.status_code == 200:
    subs = response.json()
    print(f"✓ Retrieved {len(subs)} subscription(s)")
else:
    print(f"✗ Error: {response.text}")

# Test 3: Create a transaction
if subscription_id:
    print("\n3. Testing transaction creation...")
    transaction_data = {
        "subscription_id": subscription_id,
        "date": "2024-01-15T10:30:00",
        "amount": 199.0
    }
    response = client.post("/api/transactions/", json=transaction_data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        trans = response.json()
        print(f"✓ Created transaction (ID: {trans['id']})")
    else:
        print(f"✗ Error: {response.text}")

# Test 4: Create a pause period
if subscription_id:
    print("\n4. Testing pause period creation...")
    pause_data = {
        "subscription_id": subscription_id,
        "start_date": "2024-02-01T00:00:00",
        "end_date": "2024-02-29T23:59:59"
    }
    response = client.post("/api/pause-periods/", json=pause_data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        pause = response.json()
        print(f"✓ Created pause period (ID: {pause['id']})")
        pause_id = pause['id']
    else:
        print(f"✗ Error: {response.text}")
        print(f"Response body: {response.json()}")
        pause_id = None

# Test 5: Create a trial period
if subscription_id:
    print("\n5. Testing trial period creation...")
    trial_data = {
        "subscription_id": subscription_id,
        "start_date": "2024-01-01T00:00:00",
        "end_date": "2024-01-14T23:59:59"
    }
    response = client.post("/api/trial-periods/", json=trial_data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        trial = response.json()
        print(f"✓ Created trial period (ID: {trial['id']})")
    else:
        print(f"✗ Error: {response.text}")

# Test 6: Get analytics totals
print("\n6. Testing analytics totals...")
response = client.get("/api/analytics/totals")
print(f"Status: {response.status_code}")
if response.status_code == 200:
    totals = response.json()
    print(f"✓ Analytics totals: {json.dumps(totals, indent=2)}")
else:
    print(f"✗ Error: {response.text}")

# Test 7: Get pie chart data
print("\n7. Testing pie chart data...")
response = client.get("/api/analytics/charts/pie")
print(f"Status: {response.status_code}")
if response.status_code == 200:
    chart = response.json()
    print(f"✓ Pie chart has {len(chart['labels'])} items")
else:
    print(f"✗ Error: {response.text}")

# Test 8: Search subscriptions
print("\n8. Testing subscription search...")
response = client.get("/api/subscriptions/search?q=Net")
print(f"Status: {response.status_code}")
if response.status_code == 200:
    results = response.json()
    print(f"✓ Found {len(results)} subscription(s)")
else:
    print(f"✗ Error: {response.text}")

# Test 9: Update subscription
if subscription_id:
    print("\n9. Testing subscription update...")
    update_data = {
        "price": 249.0
    }
    response = client.put(f"/api/subscriptions/{subscription_id}", json=update_data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        updated = response.json()
        print(f"✓ Updated subscription price to {updated['price']}")
    else:
        print(f"✗ Error: {response.text}")

# Test 10: Export CSV
print("\n10. Testing CSV export...")
response = client.get("/api/export/csv")
print(f"Status: {response.status_code}")
if response.status_code == 200:
    print(f"✓ CSV export successful")
    print(f"First 200 chars: {response.text[:200]}...")
else:
    print(f"✗ Error: {response.text}")

print("\n" + "="*60)
print("TEST SUMMARY")
print("="*60)
print("All core functionality has been tested.")
print("Check the results above for any failures.")
