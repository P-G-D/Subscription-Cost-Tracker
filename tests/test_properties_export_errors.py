"""
Property-based tests for CSV export and error handling
Feature: subscription-tracker
"""
import pytest
import csv
import io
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
negative_prices = st.decimals(min_value=-1000, max_value=-0.01, places=2)
interval_values = st.integers(min_value=1, max_value=365)
valid_interval_units = st.sampled_from(['days', 'weeks', 'months', 'years'])
invalid_interval_units = st.text(min_size=1).filter(
    lambda x: x not in ['days', 'weeks', 'months', 'years']
)


# Feature: subscription-tracker, Property 46: CSV export completeness
@settings(max_examples=50)
@given(
    sub_name=subscription_names,
    sub_price=prices,
    sub_interval_value=interval_values,
    sub_interval_unit=valid_interval_units,
    transaction_amounts=st.lists(prices, min_size=1, max_size=10)
)
def test_property_46_csv_export_completeness(
    sub_name, sub_price, sub_interval_value, sub_interval_unit, transaction_amounts
):
    """
    For any set of transactions, the CSV export should contain a row for each transaction
    with date, amount, and subscription name.
    Validates: Requirements 16.1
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
    
    # Create transactions
    for i, amount in enumerate(transaction_amounts):
        transaction_data = {
            "subscription_id": subscription_id,
            "date": (datetime.now() - timedelta(days=i)).isoformat(),
            "amount": float(amount)
        }
        response = client.post("/api/transactions/", json=transaction_data)
        assert response.status_code == 200
    
    # Export CSV
    response = client.get("/api/export/csv")
    assert response.status_code == 200
    
    csv_content = response.text
    
    # Parse CSV
    csv_reader = csv.DictReader(io.StringIO(csv_content))
    rows = list(csv_reader)
    
    # Verify we have rows for transactions
    transaction_rows = [row for row in rows if 'date' in row and row['date']]
    
    # Verify each transaction is in the CSV
    assert len(transaction_rows) >= len(transaction_amounts)
    
    # Verify each row has required fields
    for row in transaction_rows:
        assert 'date' in row
        assert 'amount' in row
        assert 'subscription_name' in row or 'subscription' in row or 'name' in row


# Feature: subscription-tracker, Property 47: CSV export includes metrics
@settings(max_examples=50)
@given(
    subscriptions=st.lists(
        st.tuples(subscription_names, prices, interval_values, valid_interval_units),
        min_size=1,
        max_size=5
    )
)
def test_property_47_csv_export_includes_metrics(subscriptions):
    """
    For any set of subscriptions, the CSV export should include calculated metrics
    (daily, weekly, monthly, yearly costs) for each subscription.
    Validates: Requirements 16.2
    """
    # Create subscriptions
    for name, price, interval_value, interval_unit in subscriptions:
        subscription_data = {
            "name": name,
            "price": float(price),
            "interval_value": interval_value,
            "interval_unit": interval_unit
        }
        response = client.post("/api/subscriptions/", json=subscription_data)
        assert response.status_code == 200
    
    # Export CSV
    response = client.get("/api/export/csv")
    assert response.status_code == 200
    
    csv_content = response.text
    
    # Parse CSV
    csv_reader = csv.DictReader(io.StringIO(csv_content))
    rows = list(csv_reader)
    
    # Verify CSV has content
    assert len(rows) > 0
    
    # Check if metrics are included in headers or rows
    headers = csv_reader.fieldnames if hasattr(csv_reader, 'fieldnames') else []
    first_row = rows[0] if rows else {}
    
    # Verify some cost metrics are present (either in headers or data)
    has_metrics = any(
        key in str(headers) + str(first_row.keys())
        for key in ['daily', 'weekly', 'monthly', 'yearly', 'cost']
    )
    
    assert has_metrics, "CSV should include cost metrics"


# Feature: subscription-tracker, Property 48: CSV format validity
@settings(max_examples=50)
@given(
    subscriptions=st.lists(
        st.tuples(subscription_names, prices, interval_values, valid_interval_units),
        min_size=1,
        max_size=5
    )
)
def test_property_48_csv_format_validity(subscriptions):
    """
    For any generated CSV, parsing it as a CSV file should successfully extract
    all data with proper headers and comma-separated values.
    Validates: Requirements 16.3
    """
    # Create subscriptions
    for name, price, interval_value, interval_unit in subscriptions:
        subscription_data = {
            "name": name,
            "price": float(price),
            "interval_value": interval_value,
            "interval_unit": interval_unit
        }
        response = client.post("/api/subscriptions/", json=subscription_data)
        assert response.status_code == 200
    
    # Export CSV
    response = client.get("/api/export/csv")
    assert response.status_code == 200
    
    csv_content = response.text
    
    # Verify CSV can be parsed
    try:
        csv_reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(csv_reader)
        
        # Verify we got rows
        assert len(rows) > 0
        
        # Verify headers exist
        assert csv_reader.fieldnames is not None
        assert len(csv_reader.fieldnames) > 0
        
        # Verify each row has the same number of fields as headers
        for row in rows:
            assert len(row) == len(csv_reader.fieldnames)
        
    except csv.Error as e:
        pytest.fail(f"CSV parsing failed: {e}")


# Feature: subscription-tracker, Property 49: Negative price rejection
@settings(max_examples=100)
@given(
    name=subscription_names,
    price=negative_prices,
    interval_value=interval_values,
    interval_unit=valid_interval_units
)
def test_property_49_negative_price_rejection(name, price, interval_value, interval_unit):
    """
    For any negative price value, attempting to create a subscription
    should be rejected with a clear error message.
    Validates: Requirements 17.2
    """
    subscription_data = {
        "name": name,
        "price": float(price),
        "interval_value": interval_value,
        "interval_unit": interval_unit
    }
    
    response = client.post("/api/subscriptions/", json=subscription_data)
    
    # Should be rejected (422 for validation error or 400 for bad request)
    assert response.status_code in [400, 422], \
        f"Should reject negative price {price}, got status {response.status_code}"
    
    # Verify error message is present
    error_data = response.json()
    assert 'detail' in error_data or 'message' in error_data or 'error' in error_data


# Feature: subscription-tracker, Property 50: Invalid interval unit rejection with clear message
@settings(max_examples=100)
@given(
    name=subscription_names,
    price=prices,
    interval_value=interval_values,
    interval_unit=invalid_interval_units
)
def test_property_50_invalid_interval_unit_rejection_with_clear_message(
    name, price, interval_value, interval_unit
):
    """
    For any interval unit that is not 'days', 'weeks', 'months', or 'years',
    attempting to create a subscription should be rejected with a clear error message.
    Validates: Requirements 17.3
    """
    subscription_data = {
        "name": name,
        "price": float(price),
        "interval_value": interval_value,
        "interval_unit": interval_unit
    }
    
    response = client.post("/api/subscriptions/", json=subscription_data)
    
    # Should be rejected (422 for validation error)
    assert response.status_code == 422, \
        f"Should reject invalid interval unit '{interval_unit}', got status {response.status_code}"
    
    # Verify error message is present
    error_data = response.json()
    assert 'detail' in error_data or 'message' in error_data or 'error' in error_data


# Feature: subscription-tracker, Property 51: Invalid pause period rejection
@settings(max_examples=100)
@given(
    sub_name=subscription_names,
    sub_price=prices,
    sub_interval_value=interval_values,
    sub_interval_unit=valid_interval_units,
    days_offset=st.integers(min_value=1, max_value=30)
)
def test_property_51_invalid_pause_period_rejection(
    sub_name, sub_price, sub_interval_value, sub_interval_unit, days_offset
):
    """
    For any pause period where end_date is before or equal to start_date,
    attempting to create it should be rejected with a clear error message.
    Validates: Requirements 17.6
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
    
    # Create invalid pause period (end_date before start_date)
    start_date = datetime.now()
    end_date = start_date - timedelta(days=days_offset)  # End before start
    
    pause_data = {
        "subscription_id": subscription_id,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat()
    }
    
    response = client.post("/api/pause-periods/", json=pause_data)
    
    # Should be rejected (422 for validation error or 400 for bad request)
    assert response.status_code in [400, 422], \
        f"Should reject invalid pause period, got status {response.status_code}"
    
    # Verify error message is present
    error_data = response.json()
    assert 'detail' in error_data or 'message' in error_data or 'error' in error_data
