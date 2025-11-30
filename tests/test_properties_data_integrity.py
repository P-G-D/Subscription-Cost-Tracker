"""
Property-based tests for data integrity
Feature: subscription-tracker
"""
import pytest
from hypothesis import given, strategies as st, settings
from hypothesis import assume
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
from app.main import app
from app.database import Base, engine, SessionLocal

# Initialize database for tests
@pytest.fixture(scope="function", autouse=True)
def setup_database():
    """Reset database before each test"""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def get_client():
    """Get test client"""
    return TestClient(app)


# Hypothesis strategies for generating test data
valid_interval_units = st.sampled_from(['days', 'weeks', 'months', 'years'])
invalid_interval_units = st.text(min_size=1).filter(
    lambda x: x not in ['days', 'weeks', 'months', 'years']
)
subscription_names = st.text(min_size=1, max_size=100)
prices = st.decimals(min_value=0.01, max_value=10000, places=2)
interval_values = st.integers(min_value=1, max_value=365)
categories = st.sampled_from(['streaming', 'software', 'utilities', 'entertainment', 'other'])
currencies = st.sampled_from(['USD', 'EUR', 'GBP', 'INR'])
tax_rates = st.decimals(min_value=0, max_value=100, places=2)


# Feature: subscription-tracker, Property 1: Subscription creation round-trip
@settings(max_examples=100)
@given(
    name=subscription_names,
    price=prices,
    interval_value=interval_values,
    interval_unit=valid_interval_units
)
def test_property_1_subscription_creation_roundtrip(name, price, interval_value, interval_unit):
    """
    For any valid subscription data (name, price, interval value, interval unit),
    creating a subscription and then retrieving it should return all fields
    with their original values preserved.
    Validates: Requirements 1.1, 1.3
    """
    client = get_client()
    
    # Create subscription
    subscription_data = {
        "name": name,
        "price": float(price),
        "interval_value": interval_value,
        "interval_unit": interval_unit
    }
    
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200, f"Failed to create subscription: {response.text}"
    
    created = response.json()
    subscription_id = created['id']
    
    # Retrieve subscription
    response = client.get(f"/api/subscriptions/{subscription_id}")
    assert response.status_code == 200
    
    retrieved = response.json()
    
    # Verify all fields match
    assert retrieved['name'] == name
    assert abs(retrieved['price'] - float(price)) < 0.01  # Allow small floating point differences
    assert retrieved['interval_value'] == interval_value
    assert retrieved['interval_unit'] == interval_unit


# Feature: subscription-tracker, Property 2: Invalid interval unit rejection
@settings(max_examples=100)
@given(
    name=subscription_names,
    price=prices,
    interval_value=interval_values,
    interval_unit=invalid_interval_units
)
def test_property_2_invalid_interval_unit_rejection(name, price, interval_value, interval_unit):
    """
    For any string that is not 'days', 'weeks', 'months', or 'years',
    attempting to create a subscription with that interval unit should be rejected.
    Validates: Requirements 1.2
    """
    subscription_data = {
        "name": name,
        "price": float(price),
        "interval_value": interval_value,
        "interval_unit": interval_unit
    }
    
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 422, f"Should reject invalid interval unit '{interval_unit}'"


# Feature: subscription-tracker, Property 3: Subscription retrieval completeness
@settings(max_examples=50)
@given(
    subscriptions=st.lists(
        st.tuples(subscription_names, prices, interval_values, valid_interval_units),
        min_size=1,
        max_size=10
    )
)
def test_property_3_subscription_retrieval_completeness(subscriptions):
    """
    For any set of created subscriptions, retrieving all subscriptions
    should return exactly the set of subscriptions that were created.
    Validates: Requirements 1.4
    """
    created_ids = []
    
    # Create all subscriptions
    for name, price, interval_value, interval_unit in subscriptions:
        subscription_data = {
            "name": name,
            "price": float(price),
            "interval_value": interval_value,
            "interval_unit": interval_unit
        }
        response = client.post("/api/subscriptions/", json=subscription_data)
        assert response.status_code == 200
        created_ids.append(response.json()['id'])
    
    # Retrieve all subscriptions
    response = client.get("/api/subscriptions/")
    assert response.status_code == 200
    
    retrieved = response.json()
    retrieved_ids = [sub['id'] for sub in retrieved]
    
    # Verify we got exactly the subscriptions we created
    assert len(retrieved_ids) == len(created_ids)
    assert set(retrieved_ids) == set(created_ids)


# Feature: subscription-tracker, Property 4: Transaction creation with referential integrity
@settings(max_examples=100)
@given(
    sub_name=subscription_names,
    sub_price=prices,
    sub_interval_value=interval_values,
    sub_interval_unit=valid_interval_units,
    trans_amount=prices,
    days_ago=st.integers(min_value=0, max_value=365)
)
def test_property_4_transaction_creation_with_referential_integrity(
    sub_name, sub_price, sub_interval_value, sub_interval_unit, trans_amount, days_ago
):
    """
    For any valid transaction data linked to an existing subscription,
    creating the transaction should store it with the correct subscription reference maintained.
    Validates: Requirements 2.1, 2.2
    """
    # Create subscription first
    subscription_data = {
        "name": sub_name,
        "price": float(sub_price),
        "interval_value": sub_interval_value,
        "interval_unit": sub_interval_unit
    }
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    subscription_id = response.json()['id']
    
    # Create transaction
    transaction_date = datetime.now() - timedelta(days=days_ago)
    transaction_data = {
        "subscription_id": subscription_id,
        "date": transaction_date.isoformat(),
        "amount": float(trans_amount)
    }
    
    response = client.post("/api/transactions/", json=transaction_data)
    assert response.status_code == 200
    
    created_transaction = response.json()
    
    # Verify referential integrity
    assert created_transaction['subscription_id'] == subscription_id
    assert abs(created_transaction['amount'] - float(trans_amount)) < 0.01


# Feature: subscription-tracker, Property 5: Transaction filtering by subscription
@settings(max_examples=50)
@given(
    sub_name=subscription_names,
    sub_price=prices,
    sub_interval_value=interval_values,
    sub_interval_unit=valid_interval_units,
    num_transactions=st.integers(min_value=1, max_value=10)
)
def test_property_5_transaction_filtering_by_subscription(
    sub_name, sub_price, sub_interval_value, sub_interval_unit, num_transactions
):
    """
    For any subscription, all transactions returned when filtering by that subscription
    should have a subscription_id matching the filter.
    Validates: Requirements 2.3
    """
    # Create subscription
    subscription_data = {
        "name": sub_name,
        "price": float(sub_price),
        "interval_value": sub_interval_value,
        "interval_unit": sub_interval_unit
    }
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    subscription_id = response.json()['id']
    
    # Create multiple transactions
    for i in range(num_transactions):
        transaction_data = {
            "subscription_id": subscription_id,
            "date": (datetime.now() - timedelta(days=i)).isoformat(),
            "amount": float(sub_price)
        }
        response = client.post("/api/transactions/", json=transaction_data)
        assert response.status_code == 200
    
    # Get transactions for this subscription
    response = client.get(f"/api/transactions/subscription/{subscription_id}")
    assert response.status_code == 200
    
    transactions = response.json()
    
    # Verify all transactions belong to this subscription
    assert len(transactions) == num_transactions
    for trans in transactions:
        assert trans['subscription_id'] == subscription_id


# Feature: subscription-tracker, Property 6: Transaction filtering by month
@settings(max_examples=50)
@given(
    sub_name=subscription_names,
    sub_price=prices,
    sub_interval_value=interval_values,
    sub_interval_unit=valid_interval_units,
    year=st.integers(min_value=2020, max_value=2025),
    month=st.integers(min_value=1, max_value=12)
)
def test_property_6_transaction_filtering_by_month(
    sub_name, sub_price, sub_interval_value, sub_interval_unit, year, month
):
    """
    For any month and year, all transactions returned when filtering by that month
    should have dates within that month.
    Validates: Requirements 2.4
    """
    # Create subscription
    subscription_data = {
        "name": sub_name,
        "price": float(sub_price),
        "interval_value": sub_interval_value,
        "interval_unit": sub_interval_unit
    }
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    subscription_id = response.json()['id']
    
    # Create transactions in the target month and other months
    target_date = datetime(year, month, 15)
    other_date = datetime(year, (month % 12) + 1, 15) if month < 12 else datetime(year + 1, 1, 15)
    
    # Transaction in target month
    transaction_data = {
        "subscription_id": subscription_id,
        "date": target_date.isoformat(),
        "amount": float(sub_price)
    }
    response = client.post("/api/transactions/", json=transaction_data)
    assert response.status_code == 200
    
    # Transaction in other month
    transaction_data = {
        "subscription_id": subscription_id,
        "date": other_date.isoformat(),
        "amount": float(sub_price)
    }
    response = client.post("/api/transactions/", json=transaction_data)
    assert response.status_code == 200
    
    # Get transactions for target month
    response = client.get(f"/api/transactions/?month={month}&year={year}")
    assert response.status_code == 200
    
    transactions = response.json()
    
    # Verify all transactions are in the target month
    for trans in transactions:
        trans_date = datetime.fromisoformat(trans['date'].replace('Z', '+00:00'))
        assert trans_date.year == year
        assert trans_date.month == month


# Feature: subscription-tracker, Property 7: Transaction filtering by year
@settings(max_examples=50)
@given(
    sub_name=subscription_names,
    sub_price=prices,
    sub_interval_value=interval_values,
    sub_interval_unit=valid_interval_units,
    year=st.integers(min_value=2020, max_value=2025)
)
def test_property_7_transaction_filtering_by_year(
    sub_name, sub_price, sub_interval_value, sub_interval_unit, year
):
    """
    For any year, all transactions returned when filtering by that year
    should have dates within that year.
    Validates: Requirements 2.5
    """
    # Create subscription
    subscription_data = {
        "name": sub_name,
        "price": float(sub_price),
        "interval_value": sub_interval_value,
        "interval_unit": sub_interval_unit
    }
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    subscription_id = response.json()['id']
    
    # Create transactions in target year and other year
    target_date = datetime(year, 6, 15)
    other_date = datetime(year + 1, 6, 15)
    
    # Transaction in target year
    transaction_data = {
        "subscription_id": subscription_id,
        "date": target_date.isoformat(),
        "amount": float(sub_price)
    }
    response = client.post("/api/transactions/", json=transaction_data)
    assert response.status_code == 200
    
    # Transaction in other year
    transaction_data = {
        "subscription_id": subscription_id,
        "date": other_date.isoformat(),
        "amount": float(sub_price)
    }
    response = client.post("/api/transactions/", json=transaction_data)
    assert response.status_code == 200
    
    # Get transactions for target year
    response = client.get(f"/api/transactions/?year={year}")
    assert response.status_code == 200
    
    transactions = response.json()
    
    # Verify all transactions are in the target year
    for trans in transactions:
        trans_date = datetime.fromisoformat(trans['date'].replace('Z', '+00:00'))
        assert trans_date.year == year


# Feature: subscription-tracker, Property 8: Pause period creation round-trip
@settings(max_examples=100)
@given(
    sub_name=subscription_names,
    sub_price=prices,
    sub_interval_value=interval_values,
    sub_interval_unit=valid_interval_units,
    start_days_ago=st.integers(min_value=10, max_value=100),
    duration_days=st.integers(min_value=1, max_value=30)
)
def test_property_8_pause_period_creation_roundtrip(
    sub_name, sub_price, sub_interval_value, sub_interval_unit, start_days_ago, duration_days
):
    """
    For any valid pause period with start and end dates, creating it and retrieving it
    should return the same dates linked to the correct subscription.
    Validates: Requirements 3.1
    """
    # Create subscription
    subscription_data = {
        "name": sub_name,
        "price": float(sub_price),
        "interval_value": sub_interval_value,
        "interval_unit": sub_interval_unit
    }
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    subscription_id = response.json()['id']
    
    # Create pause period
    start_date = datetime.now() - timedelta(days=start_days_ago)
    end_date = start_date + timedelta(days=duration_days)
    
    pause_data = {
        "subscription_id": subscription_id,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat()
    }
    
    response = client.post("/api/pause-periods/", json=pause_data)
    assert response.status_code == 200
    
    created_pause = response.json()
    
    # Retrieve pause periods for subscription
    response = client.get(f"/api/pause-periods/subscription/{subscription_id}")
    assert response.status_code == 200
    
    pause_periods = response.json()
    
    # Verify pause period was created correctly
    assert len(pause_periods) == 1
    retrieved_pause = pause_periods[0]
    assert retrieved_pause['subscription_id'] == subscription_id
    
    # Verify dates (allowing for timezone/formatting differences)
    retrieved_start = datetime.fromisoformat(retrieved_pause['start_date'].replace('Z', '+00:00'))
    retrieved_end = datetime.fromisoformat(retrieved_pause['end_date'].replace('Z', '+00:00'))
    
    # Check dates are within 1 second (to handle any precision loss)
    assert abs((retrieved_start - start_date.replace(tzinfo=None)).total_seconds()) < 1
    assert abs((retrieved_end - end_date.replace(tzinfo=None)).total_seconds()) < 1


# Feature: subscription-tracker, Property 11: Pause period cancellation restores costs
@settings(max_examples=50)
@given(
    sub_name=subscription_names,
    sub_price=prices,
    sub_interval_value=interval_values,
    sub_interval_unit=valid_interval_units,
    start_days_ago=st.integers(min_value=10, max_value=100),
    duration_days=st.integers(min_value=1, max_value=30)
)
def test_property_11_pause_period_cancellation_restores_costs(
    sub_name, sub_price, sub_interval_value, sub_interval_unit, start_days_ago, duration_days
):
    """
    For any subscription with a pause period, deleting the pause period
    should restore cost calculations to include the previously paused time range.
    Validates: Requirements 3.4, 3.5
    """
    # Create subscription
    subscription_data = {
        "name": sub_name,
        "price": float(sub_price),
        "interval_value": sub_interval_value,
        "interval_unit": sub_interval_unit
    }
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    subscription_id = response.json()['id']
    
    # Get initial costs (without pause)
    response = client.get(f"/api/subscriptions/{subscription_id}")
    assert response.status_code == 200
    initial_costs = response.json()
    initial_daily = initial_costs['daily_cost']
    initial_monthly = initial_costs['monthly_cost']
    
    # Create pause period
    start_date = datetime.now() - timedelta(days=start_days_ago)
    end_date = start_date + timedelta(days=duration_days)
    
    pause_data = {
        "subscription_id": subscription_id,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat()
    }
    
    response = client.post("/api/pause-periods/", json=pause_data)
    assert response.status_code == 200
    pause_id = response.json()['id']
    
    # Delete pause period
    response = client.delete(f"/api/pause-periods/{pause_id}")
    assert response.status_code == 200
    
    # Get costs after pause deletion
    response = client.get(f"/api/subscriptions/{subscription_id}")
    assert response.status_code == 200
    restored_costs = response.json()
    restored_daily = restored_costs['daily_cost']
    restored_monthly = restored_costs['monthly_cost']
    
    # Verify costs are restored to original values
    assert abs(restored_daily - initial_daily) < 0.01
    assert abs(restored_monthly - initial_monthly) < 0.01
