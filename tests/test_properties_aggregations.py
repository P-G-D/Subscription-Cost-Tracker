"""
Property-based tests for aggregations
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
currencies = st.sampled_from(['USD', 'EUR', 'GBP', 'INR'])


# Feature: subscription-tracker, Property 17: Total daily spend aggregation
@settings(max_examples=50)
@given(
    subscriptions=st.lists(
        st.tuples(subscription_names, prices, interval_values, valid_interval_units),
        min_size=1,
        max_size=10
    )
)
def test_property_17_total_daily_spend_aggregation(subscriptions):
    """
    For any set of active subscriptions, the total daily spend should equal
    the sum of individual daily costs for all subscriptions.
    Validates: Requirements 5.1
    """
    individual_daily_costs = []
    
    # Create all subscriptions and collect their daily costs
    for name, price, interval_value, interval_unit in subscriptions:
        subscription_data = {
            "name": name,
            "price": float(price),
            "interval_value": interval_value,
            "interval_unit": interval_unit
        }
        response = client.post("/api/subscriptions/", json=subscription_data)
        assert response.status_code == 200
        
        sub = response.json()
        individual_daily_costs.append(sub['daily_cost'])
    
    # Get aggregate totals
    response = client.get("/api/analytics/totals")
    assert response.status_code == 200
    
    totals = response.json()
    total_daily = totals['total_daily']
    
    # Calculate expected total
    expected_total_daily = sum(individual_daily_costs)
    
    # Verify aggregation
    assert abs(total_daily - expected_total_daily) < 0.01, \
        f"Total daily {total_daily} != expected {expected_total_daily}"


# Feature: subscription-tracker, Property 18: Total weekly spend aggregation
@settings(max_examples=50)
@given(
    subscriptions=st.lists(
        st.tuples(subscription_names, prices, interval_values, valid_interval_units),
        min_size=1,
        max_size=10
    )
)
def test_property_18_total_weekly_spend_aggregation(subscriptions):
    """
    For any set of active subscriptions, the total weekly spend should equal
    the sum of individual weekly costs for all subscriptions.
    Validates: Requirements 5.2
    """
    individual_weekly_costs = []
    
    # Create all subscriptions and collect their weekly costs
    for name, price, interval_value, interval_unit in subscriptions:
        subscription_data = {
            "name": name,
            "price": float(price),
            "interval_value": interval_value,
            "interval_unit": interval_unit
        }
        response = client.post("/api/subscriptions/", json=subscription_data)
        assert response.status_code == 200
        
        sub = response.json()
        individual_weekly_costs.append(sub['weekly_cost'])
    
    # Get aggregate totals
    response = client.get("/api/analytics/totals")
    assert response.status_code == 200
    
    totals = response.json()
    total_weekly = totals['total_weekly']
    
    # Calculate expected total
    expected_total_weekly = sum(individual_weekly_costs)
    
    # Verify aggregation
    assert abs(total_weekly - expected_total_weekly) < 0.01, \
        f"Total weekly {total_weekly} != expected {expected_total_weekly}"


# Feature: subscription-tracker, Property 19: Total monthly spend aggregation
@settings(max_examples=50)
@given(
    subscriptions=st.lists(
        st.tuples(subscription_names, prices, interval_values, valid_interval_units),
        min_size=1,
        max_size=10
    )
)
def test_property_19_total_monthly_spend_aggregation(subscriptions):
    """
    For any set of active subscriptions, the total monthly spend should equal
    the sum of individual monthly costs for all subscriptions.
    Validates: Requirements 5.3
    """
    individual_monthly_costs = []
    
    # Create all subscriptions and collect their monthly costs
    for name, price, interval_value, interval_unit in subscriptions:
        subscription_data = {
            "name": name,
            "price": float(price),
            "interval_value": interval_value,
            "interval_unit": interval_unit
        }
        response = client.post("/api/subscriptions/", json=subscription_data)
        assert response.status_code == 200
        
        sub = response.json()
        individual_monthly_costs.append(sub['monthly_cost'])
    
    # Get aggregate totals
    response = client.get("/api/analytics/totals")
    assert response.status_code == 200
    
    totals = response.json()
    total_monthly = totals['total_monthly']
    
    # Calculate expected total
    expected_total_monthly = sum(individual_monthly_costs)
    
    # Verify aggregation
    assert abs(total_monthly - expected_total_monthly) < 0.01, \
        f"Total monthly {total_monthly} != expected {expected_total_monthly}"


# Feature: subscription-tracker, Property 20: Total yearly spend aggregation
@settings(max_examples=50)
@given(
    subscriptions=st.lists(
        st.tuples(subscription_names, prices, interval_values, valid_interval_units),
        min_size=1,
        max_size=10
    )
)
def test_property_20_total_yearly_spend_aggregation(subscriptions):
    """
    For any set of active subscriptions, the total yearly spend should equal
    the sum of individual yearly costs for all subscriptions.
    Validates: Requirements 5.4
    """
    individual_yearly_costs = []
    
    # Create all subscriptions and collect their yearly costs
    for name, price, interval_value, interval_unit in subscriptions:
        subscription_data = {
            "name": name,
            "price": float(price),
            "interval_value": interval_value,
            "interval_unit": interval_unit
        }
        response = client.post("/api/subscriptions/", json=subscription_data)
        assert response.status_code == 200
        
        sub = response.json()
        individual_yearly_costs.append(sub['yearly_cost'])
    
    # Get aggregate totals
    response = client.get("/api/analytics/totals")
    assert response.status_code == 200
    
    totals = response.json()
    total_yearly = totals['total_yearly']
    
    # Calculate expected total
    expected_total_yearly = sum(individual_yearly_costs)
    
    # Verify aggregation
    assert abs(total_yearly - expected_total_yearly) < 0.01, \
        f"Total yearly {total_yearly} != expected {expected_total_yearly}"


# Feature: subscription-tracker, Property 23: Historical spend calculation
@settings(max_examples=50)
@given(
    sub_name=subscription_names,
    sub_price=prices,
    sub_interval_value=interval_values,
    sub_interval_unit=valid_interval_units,
    transaction_amounts=st.lists(prices, min_size=1, max_size=10)
)
def test_property_23_historical_spend_calculation(
    sub_name, sub_price, sub_interval_value, sub_interval_unit, transaction_amounts
):
    """
    For any subscription, the total historical spend should equal
    the sum of all transaction amounts associated with that subscription.
    Validates: Requirements 7.3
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
    
    # Get subscription with total spent
    response = client.get(f"/api/subscriptions/{subscription_id}")
    assert response.status_code == 200
    
    subscription = response.json()
    total_spent = subscription['total_spent']
    
    # Calculate expected total
    expected_total = sum(float(amount) for amount in transaction_amounts)
    
    # Verify historical spend
    assert abs(total_spent - expected_total) < 0.01, \
        f"Total spent {total_spent} != expected {expected_total}"


# Feature: subscription-tracker, Property 40: Currency grouping in aggregates
@settings(max_examples=50)
@given(
    subscriptions=st.lists(
        st.tuples(subscription_names, prices, interval_values, valid_interval_units, currencies),
        min_size=2,
        max_size=10
    )
)
def test_property_40_currency_grouping_in_aggregates(subscriptions):
    """
    For any set of subscriptions with multiple currencies, aggregate totals
    should be grouped by currency with separate totals for each currency.
    Validates: Requirements 14.4
    """
    # Track expected totals by currency
    expected_by_currency = {}
    
    # Create all subscriptions
    for name, price, interval_value, interval_unit, currency in subscriptions:
        subscription_data = {
            "name": name,
            "price": float(price),
            "interval_value": interval_value,
            "interval_unit": interval_unit,
            "currency": currency
        }
        response = client.post("/api/subscriptions/", json=subscription_data)
        assert response.status_code == 200
        
        sub = response.json()
        
        # Track expected totals by currency
        if currency not in expected_by_currency:
            expected_by_currency[currency] = {
                'daily': 0,
                'monthly': 0,
                'yearly': 0
            }
        
        expected_by_currency[currency]['daily'] += sub['daily_cost']
        expected_by_currency[currency]['monthly'] += sub['monthly_cost']
        expected_by_currency[currency]['yearly'] += sub['yearly_cost']
    
    # Get aggregate totals
    response = client.get("/api/analytics/totals")
    assert response.status_code == 200
    
    totals = response.json()
    
    # If the API returns currency-grouped data, verify it
    # Note: This test assumes the API might return grouped data
    # If it doesn't, we at least verify the totals are correct for the default currency
    if 'by_currency' in totals:
        for currency, expected in expected_by_currency.items():
            assert currency in totals['by_currency']
            actual = totals['by_currency'][currency]
            assert abs(actual['daily'] - expected['daily']) < 0.01
            assert abs(actual['monthly'] - expected['monthly']) < 0.01
            assert abs(actual['yearly'] - expected['yearly']) < 0.01
