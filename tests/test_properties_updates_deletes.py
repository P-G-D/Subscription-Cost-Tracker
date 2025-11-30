"""
Property-based tests for updates and deletes
Feature: subscription-tracker
"""
import pytest
from hypothesis import given, strategies as st, settings
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
from app.main import app
from app.database import Base, engine

# Create test client
client = TestClient(app)

# Initialize database for tests
@pytest.fixture(scope="function", autouse=True)
def setup_database():
    """Reset database before each test"""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


# Hypothesis strategies
subscription_names = st.text(min_size=1, max_size=100)
prices = st.decimals(min_value=0.01, max_value=1000, places=2)
interval_values = st.integers(min_value=1, max_value=365)
valid_interval_units = st.sampled_from(['days', 'weeks', 'months', 'years'])


# Feature: subscription-tracker, Property 42: Subscription name update preserves history
@settings(max_examples=50)
@given(
    original_name=subscription_names,
    new_name=subscription_names,
    price=prices,
    interval_value=interval_values,
    interval_unit=valid_interval_units,
    num_transactions=st.integers(min_value=1, max_value=5)
)
def test_property_42_subscription_name_update_preserves_history(
    original_name, new_name, price, interval_value, interval_unit, num_transactions
):
    """
    For any subscription with associated transactions, updating the subscription name
    should not affect the transaction records or their linkage to the subscription.
    Validates: Requirements 15.1
    """
    # Create subscription
    subscription_data = {
        "name": original_name,
        "price": float(price),
        "interval_value": interval_value,
        "interval_unit": interval_unit
    }
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    subscription_id = response.json()['id']
    
    # Create transactions
    transaction_ids = []
    for i in range(num_transactions):
        transaction_data = {
            "subscription_id": subscription_id,
            "date": (datetime.now() - timedelta(days=i)).isoformat(),
            "amount": float(price)
        }
        response = client.post("/api/transactions/", json=transaction_data)
        assert response.status_code == 200
        transaction_ids.append(response.json()['id'])
    
    # Update subscription name
    update_data = {
        "name": new_name
    }
    response = client.put(f"/api/subscriptions/{subscription_id}", json=update_data)
    assert response.status_code == 200
    
    # Verify transactions still exist and are linked correctly
    response = client.get(f"/api/transactions/subscription/{subscription_id}")
    assert response.status_code == 200
    
    transactions = response.json()
    
    # Verify all transactions are still there
    assert len(transactions) == num_transactions
    
    # Verify all transactions still reference the subscription
    for trans in transactions:
        assert trans['subscription_id'] == subscription_id


# Feature: subscription-tracker, Property 43: Price update triggers cost recalculation
@settings(max_examples=100)
@given(
    name=subscription_names,
    original_price=prices,
    new_price=prices,
    interval_value=interval_values,
    interval_unit=valid_interval_units
)
def test_property_43_price_update_triggers_cost_recalculation(
    name, original_price, new_price, interval_value, interval_unit
):
    """
    For any subscription, updating the price should result in all cost metrics
    (daily, weekly, monthly, yearly) being recalculated based on the new price.
    Validates: Requirements 15.2
    """
    # Create subscription with original price
    subscription_data = {
        "name": name,
        "price": float(original_price),
        "interval_value": interval_value,
        "interval_unit": interval_unit
    }
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    subscription_id = response.json()['id']
    
    # Update price
    update_data = {
        "price": float(new_price)
    }
    response = client.put(f"/api/subscriptions/{subscription_id}", json=update_data)
    assert response.status_code == 200
    
    updated_subscription = response.json()
    
    # Calculate expected costs with new price
    days_per_unit = {
        'days': 1,
        'weeks': 7,
        'months': 30.4375,
        'years': 365.25
    }
    
    expected_daily_cost = float(new_price) / (interval_value * days_per_unit[interval_unit])
    expected_weekly_cost = expected_daily_cost * 7
    expected_monthly_cost = expected_daily_cost * 30.4375
    expected_yearly_cost = expected_daily_cost * 365.25
    
    # Verify costs are recalculated
    assert abs(updated_subscription['daily_cost'] - expected_daily_cost) < 0.01
    assert abs(updated_subscription['weekly_cost'] - expected_weekly_cost) < 0.01
    assert abs(updated_subscription['monthly_cost'] - expected_monthly_cost) < 0.01
    assert abs(updated_subscription['yearly_cost'] - expected_yearly_cost) < 0.01


# Feature: subscription-tracker, Property 44: Interval update triggers cost recalculation
@settings(max_examples=100)
@given(
    name=subscription_names,
    price=prices,
    original_interval_value=interval_values,
    original_interval_unit=valid_interval_units,
    new_interval_value=interval_values,
    new_interval_unit=valid_interval_units
)
def test_property_44_interval_update_triggers_cost_recalculation(
    name, price, original_interval_value, original_interval_unit,
    new_interval_value, new_interval_unit
):
    """
    For any subscription, updating the interval_value or interval_unit should result
    in all cost metrics being recalculated based on the new interval.
    Validates: Requirements 15.3
    """
    # Create subscription with original interval
    subscription_data = {
        "name": name,
        "price": float(price),
        "interval_value": original_interval_value,
        "interval_unit": original_interval_unit
    }
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    subscription_id = response.json()['id']
    
    # Update interval
    update_data = {
        "interval_value": new_interval_value,
        "interval_unit": new_interval_unit
    }
    response = client.put(f"/api/subscriptions/{subscription_id}", json=update_data)
    assert response.status_code == 200
    
    updated_subscription = response.json()
    
    # Calculate expected costs with new interval
    days_per_unit = {
        'days': 1,
        'weeks': 7,
        'months': 30.4375,
        'years': 365.25
    }
    
    expected_daily_cost = float(price) / (new_interval_value * days_per_unit[new_interval_unit])
    expected_weekly_cost = expected_daily_cost * 7
    expected_monthly_cost = expected_daily_cost * 30.4375
    expected_yearly_cost = expected_daily_cost * 365.25
    
    # Verify costs are recalculated
    assert abs(updated_subscription['daily_cost'] - expected_daily_cost) < 0.01
    assert abs(updated_subscription['weekly_cost'] - expected_weekly_cost) < 0.01
    assert abs(updated_subscription['monthly_cost'] - expected_monthly_cost) < 0.01
    assert abs(updated_subscription['yearly_cost'] - expected_yearly_cost) < 0.01


# Feature: subscription-tracker, Property 45: Cascade delete on subscription removal
@settings(max_examples=50)
@given(
    name=subscription_names,
    price=prices,
    interval_value=interval_values,
    interval_unit=valid_interval_units,
    num_transactions=st.integers(min_value=1, max_value=5),
    num_pause_periods=st.integers(min_value=1, max_value=3)
)
def test_property_45_cascade_delete_on_subscription_removal(
    name, price, interval_value, interval_unit, num_transactions, num_pause_periods
):
    """
    For any subscription with associated transactions and pause periods,
    deleting the subscription should also remove all associated transactions and pause periods.
    Validates: Requirements 15.4
    """
    # Create subscription
    subscription_data = {
        "name": name,
        "price": float(price),
        "interval_value": interval_value,
        "interval_unit": interval_unit
    }
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    subscription_id = response.json()['id']
    
    # Create transactions
    for i in range(num_transactions):
        transaction_data = {
            "subscription_id": subscription_id,
            "date": (datetime.now() - timedelta(days=i)).isoformat(),
            "amount": float(price)
        }
        response = client.post("/api/transactions/", json=transaction_data)
        assert response.status_code == 200
    
    # Create pause periods
    for i in range(num_pause_periods):
        start_date = datetime.now() - timedelta(days=100 + i * 40)
        end_date = start_date + timedelta(days=10)
        
        pause_data = {
            "subscription_id": subscription_id,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        }
        response = client.post("/api/pause-periods/", json=pause_data)
        assert response.status_code == 200
    
    # Verify transactions and pause periods exist
    response = client.get(f"/api/transactions/subscription/{subscription_id}")
    assert response.status_code == 200
    assert len(response.json()) == num_transactions
    
    response = client.get(f"/api/pause-periods/subscription/{subscription_id}")
    assert response.status_code == 200
    assert len(response.json()) == num_pause_periods
    
    # Delete subscription
    response = client.delete(f"/api/subscriptions/{subscription_id}")
    assert response.status_code == 200
    
    # Verify subscription is deleted
    response = client.get(f"/api/subscriptions/{subscription_id}")
    assert response.status_code == 404
    
    # Verify transactions are deleted (cascade)
    response = client.get(f"/api/transactions/subscription/{subscription_id}")
    assert response.status_code == 200
    assert len(response.json()) == 0
    
    # Verify pause periods are deleted (cascade)
    response = client.get(f"/api/pause-periods/subscription/{subscription_id}")
    assert response.status_code == 200
    assert len(response.json()) == 0
