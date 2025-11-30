"""
Property-based tests for search and filtering
Feature: subscription-tracker
"""
import pytest
from hypothesis import given, strategies as st, settings, assume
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
subscription_names = st.text(min_size=1, max_size=100, alphabet=st.characters(min_codepoint=65, max_codepoint=122))
prices = st.decimals(min_value=0.01, max_value=1000, places=2)
interval_values = st.integers(min_value=1, max_value=365)
valid_interval_units = st.sampled_from(['days', 'weeks', 'months', 'years'])
categories = st.sampled_from(['streaming', 'software', 'utilities', 'entertainment', 'other'])


# Feature: subscription-tracker, Property 24: Search result matching
@settings(max_examples=50)
@given(
    base_name=st.text(min_size=3, max_size=20, alphabet=st.characters(min_codepoint=65, max_codepoint=90)),
    price=prices,
    interval_value=interval_values,
    interval_unit=valid_interval_units,
    num_subscriptions=st.integers(min_value=2, max_value=5)
)
def test_property_24_search_result_matching(base_name, price, interval_value, interval_unit, num_subscriptions):
    """
    For any search term, all subscriptions returned should have names
    containing the search term (case-insensitive).
    Validates: Requirements 8.1
    """
    # Create subscriptions with names containing the base_name
    for i in range(num_subscriptions):
        subscription_data = {
            "name": f"{base_name}_{i}",
            "price": float(price),
            "interval_value": interval_value,
            "interval_unit": interval_unit
        }
        response = client.post("/api/subscriptions/", json=subscription_data)
        assert response.status_code == 200
    
    # Create a subscription without the base_name
    other_subscription_data = {
        "name": "DifferentName",
        "price": float(price),
        "interval_value": interval_value,
        "interval_unit": interval_unit
    }
    response = client.post("/api/subscriptions/", json=other_subscription_data)
    assert response.status_code == 200
    
    # Search for subscriptions containing base_name
    response = client.get(f"/api/subscriptions/search?q={base_name}")
    assert response.status_code == 200
    
    results = response.json()
    
    # Verify all results contain the search term (case-insensitive)
    search_term_lower = base_name.lower()
    for sub in results:
        assert search_term_lower in sub['name'].lower(), \
            f"Subscription '{sub['name']}' does not contain search term '{base_name}'"
    
    # Verify we got the expected number of results
    assert len(results) == num_subscriptions


# Feature: subscription-tracker, Property 26: Transaction date range filtering
@settings(max_examples=50)
@given(
    sub_name=subscription_names,
    sub_price=prices,
    sub_interval_value=interval_values,
    sub_interval_unit=valid_interval_units,
    start_year=st.integers(min_value=2020, max_value=2024),
    start_month=st.integers(min_value=1, max_value=12),
    start_day=st.integers(min_value=1, max_value=28),
    range_days=st.integers(min_value=1, max_value=30)
)
def test_property_26_transaction_date_range_filtering(
    sub_name, sub_price, sub_interval_value, sub_interval_unit,
    start_year, start_month, start_day, range_days
):
    """
    For any date range (start_date, end_date), all transactions returned
    should have dates within that range (inclusive).
    Validates: Requirements 8.3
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
    
    # Define date range
    start_date = datetime(start_year, start_month, start_day)
    end_date = start_date + timedelta(days=range_days)
    
    # Create transactions inside the range
    inside_dates = [
        start_date,
        start_date + timedelta(days=range_days // 2),
        end_date
    ]
    
    for date in inside_dates:
        transaction_data = {
            "subscription_id": subscription_id,
            "date": date.isoformat(),
            "amount": float(sub_price)
        }
        response = client.post("/api/transactions/", json=transaction_data)
        assert response.status_code == 200
    
    # Create transactions outside the range
    outside_dates = [
        start_date - timedelta(days=1),
        end_date + timedelta(days=1)
    ]
    
    for date in outside_dates:
        transaction_data = {
            "subscription_id": subscription_id,
            "date": date.isoformat(),
            "amount": float(sub_price)
        }
        response = client.post("/api/transactions/", json=transaction_data)
        assert response.status_code == 200
    
    # Get transactions in date range
    response = client.get(
        f"/api/transactions/?start_date={start_date.isoformat()}&end_date={end_date.isoformat()}"
    )
    assert response.status_code == 200
    
    transactions = response.json()
    
    # Verify all transactions are within the date range
    for trans in transactions:
        trans_date = datetime.fromisoformat(trans['date'].replace('Z', '+00:00')).replace(tzinfo=None)
        assert start_date <= trans_date <= end_date, \
            f"Transaction date {trans_date} not in range [{start_date}, {end_date}]"
    
    # Verify we got the expected number of transactions (3 inside the range)
    assert len(transactions) == 3


# Feature: subscription-tracker, Property 27: Category filtering
@settings(max_examples=50)
@given(
    target_category=categories,
    other_category=categories,
    price=prices,
    interval_value=interval_values,
    interval_unit=valid_interval_units,
    num_target=st.integers(min_value=1, max_value=5),
    num_other=st.integers(min_value=1, max_value=5)
)
def test_property_27_category_filtering(
    target_category, other_category, price, interval_value, interval_unit, num_target, num_other
):
    """
    For any category, all subscriptions returned when filtering by that category
    should have their category field matching the filter.
    Validates: Requirements 8.4
    """
    # Ensure categories are different
    assume(target_category != other_category)
    
    # Create subscriptions with target category
    for i in range(num_target):
        subscription_data = {
            "name": f"Target_{i}",
            "price": float(price),
            "interval_value": interval_value,
            "interval_unit": interval_unit,
            "category": target_category
        }
        response = client.post("/api/subscriptions/", json=subscription_data)
        assert response.status_code == 200
    
    # Create subscriptions with other category
    for i in range(num_other):
        subscription_data = {
            "name": f"Other_{i}",
            "price": float(price),
            "interval_value": interval_value,
            "interval_unit": interval_unit,
            "category": other_category
        }
        response = client.post("/api/subscriptions/", json=subscription_data)
        assert response.status_code == 200
    
    # Filter by target category
    response = client.get(f"/api/subscriptions/?category={target_category}")
    assert response.status_code == 200
    
    results = response.json()
    
    # Verify all results have the target category
    for sub in results:
        assert sub['category'] == target_category, \
            f"Subscription has category '{sub['category']}' instead of '{target_category}'"
    
    # Verify we got the expected number of results
    assert len(results) == num_target
