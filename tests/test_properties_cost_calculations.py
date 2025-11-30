"""
Property-based tests for cost calculations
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
prices = st.decimals(min_value=0.01, max_value=10000, places=2)
interval_values = st.integers(min_value=1, max_value=365)
valid_interval_units = st.sampled_from(['days', 'weeks', 'months', 'years'])
tax_rates = st.decimals(min_value=0, max_value=100, places=2)


# Feature: subscription-tracker, Property 12: Daily cost calculation correctness
@settings(max_examples=100)
@given(
    name=subscription_names,
    price=prices,
    interval_value=interval_values,
    interval_unit=valid_interval_units
)
def test_property_12_daily_cost_calculation_correctness(name, price, interval_value, interval_unit):
    """
    For any subscription, the daily cost should equal price / (interval_value * days_per_interval_unit),
    where days_per_interval_unit is 1 for days, 7 for weeks, 30.4375 for months, and 365.25 for years.
    Validates: Requirements 4.1
    """
    subscription_data = {
        "name": name,
        "price": float(price),
        "interval_value": interval_value,
        "interval_unit": interval_unit
    }
    
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    
    subscription = response.json()
    daily_cost = subscription['daily_cost']
    
    # Calculate expected daily cost
    days_per_unit = {
        'days': 1,
        'weeks': 7,
        'months': 30.4375,
        'years': 365.25
    }
    
    expected_daily_cost = float(price) / (interval_value * days_per_unit[interval_unit])
    
    # Allow small floating point differences
    assert abs(daily_cost - expected_daily_cost) < 0.01, \
        f"Daily cost {daily_cost} != expected {expected_daily_cost}"


# Feature: subscription-tracker, Property 13: Weekly cost calculation correctness
@settings(max_examples=100)
@given(
    name=subscription_names,
    price=prices,
    interval_value=interval_values,
    interval_unit=valid_interval_units
)
def test_property_13_weekly_cost_calculation_correctness(name, price, interval_value, interval_unit):
    """
    For any subscription, the weekly cost should equal daily_cost * 7.
    Validates: Requirements 4.2
    """
    subscription_data = {
        "name": name,
        "price": float(price),
        "interval_value": interval_value,
        "interval_unit": interval_unit
    }
    
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    
    subscription = response.json()
    daily_cost = subscription['daily_cost']
    weekly_cost = subscription['weekly_cost']
    
    expected_weekly_cost = daily_cost * 7
    
    assert abs(weekly_cost - expected_weekly_cost) < 0.01, \
        f"Weekly cost {weekly_cost} != expected {expected_weekly_cost}"


# Feature: subscription-tracker, Property 14: Monthly cost calculation correctness
@settings(max_examples=100)
@given(
    name=subscription_names,
    price=prices,
    interval_value=interval_values,
    interval_unit=valid_interval_units
)
def test_property_14_monthly_cost_calculation_correctness(name, price, interval_value, interval_unit):
    """
    For any subscription, the monthly cost should equal daily_cost * 30.4375.
    Validates: Requirements 4.3
    """
    subscription_data = {
        "name": name,
        "price": float(price),
        "interval_value": interval_value,
        "interval_unit": interval_unit
    }
    
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    
    subscription = response.json()
    daily_cost = subscription['daily_cost']
    monthly_cost = subscription['monthly_cost']
    
    expected_monthly_cost = daily_cost * 30.4375
    
    assert abs(monthly_cost - expected_monthly_cost) < 0.01, \
        f"Monthly cost {monthly_cost} != expected {expected_monthly_cost}"


# Feature: subscription-tracker, Property 15: Yearly cost calculation correctness
@settings(max_examples=100)
@given(
    name=subscription_names,
    price=prices,
    interval_value=interval_values,
    interval_unit=valid_interval_units
)
def test_property_15_yearly_cost_calculation_correctness(name, price, interval_value, interval_unit):
    """
    For any subscription, the yearly cost should equal daily_cost * 365.25.
    Validates: Requirements 4.4
    """
    subscription_data = {
        "name": name,
        "price": float(price),
        "interval_value": interval_value,
        "interval_unit": interval_unit
    }
    
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    
    subscription = response.json()
    daily_cost = subscription['daily_cost']
    yearly_cost = subscription['yearly_cost']
    
    expected_yearly_cost = daily_cost * 365.25
    
    assert abs(yearly_cost - expected_yearly_cost) < 0.01, \
        f"Yearly cost {yearly_cost} != expected {expected_yearly_cost}"


# Feature: subscription-tracker, Property 38: Tax calculation correctness
@settings(max_examples=100)
@given(
    name=subscription_names,
    price=prices,
    interval_value=interval_values,
    interval_unit=valid_interval_units,
    tax_rate=tax_rates
)
def test_property_38_tax_calculation_correctness(name, price, interval_value, interval_unit, tax_rate):
    """
    For any subscription with a tax rate, the post-tax cost should equal
    the pre-tax cost multiplied by (1 + tax_rate / 100).
    Validates: Requirements 14.2
    """
    subscription_data = {
        "name": name,
        "price": float(price),
        "interval_value": interval_value,
        "interval_unit": interval_unit,
        "tax_rate": float(tax_rate)
    }
    
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    
    subscription = response.json()
    
    # The API returns post-tax costs, so we need to verify the relationship
    # between price and calculated costs includes tax
    daily_cost = subscription['daily_cost']
    
    # Calculate expected daily cost without tax
    days_per_unit = {
        'days': 1,
        'weeks': 7,
        'months': 30.4375,
        'years': 365.25
    }
    
    pre_tax_daily_cost = float(price) / (interval_value * days_per_unit[interval_unit])
    expected_post_tax_daily_cost = pre_tax_daily_cost * (1 + float(tax_rate) / 100)
    
    assert abs(daily_cost - expected_post_tax_daily_cost) < 0.01, \
        f"Post-tax daily cost {daily_cost} != expected {expected_post_tax_daily_cost}"


# Feature: subscription-tracker, Property 37: Multi-interval cost comparison consistency
@settings(max_examples=100)
@given(
    name=subscription_names,
    price=prices,
    interval_value=interval_values,
    interval_unit=valid_interval_units
)
def test_property_37_multi_interval_cost_comparison_consistency(name, price, interval_value, interval_unit):
    """
    For any subscription, the ratio between costs at different intervals
    should match the ratio between the time periods (e.g., yearly_cost / monthly_cost ≈ 12).
    Validates: Requirements 12.1, 12.2
    """
    subscription_data = {
        "name": name,
        "price": float(price),
        "interval_value": interval_value,
        "interval_unit": interval_unit
    }
    
    response = client.post("/api/subscriptions/", json=subscription_data)
    assert response.status_code == 200
    
    subscription = response.json()
    daily_cost = subscription['daily_cost']
    weekly_cost = subscription['weekly_cost']
    monthly_cost = subscription['monthly_cost']
    yearly_cost = subscription['yearly_cost']
    
    # Verify ratios between intervals
    # Weekly / Daily should be ~7
    if daily_cost > 0:
        ratio_weekly_daily = weekly_cost / daily_cost
        assert abs(ratio_weekly_daily - 7) < 0.01, \
            f"Weekly/Daily ratio {ratio_weekly_daily} != 7"
    
    # Monthly / Daily should be ~30.4375
    if daily_cost > 0:
        ratio_monthly_daily = monthly_cost / daily_cost
        assert abs(ratio_monthly_daily - 30.4375) < 0.01, \
            f"Monthly/Daily ratio {ratio_monthly_daily} != 30.4375"
    
    # Yearly / Daily should be ~365.25
    if daily_cost > 0:
        ratio_yearly_daily = yearly_cost / daily_cost
        assert abs(ratio_yearly_daily - 365.25) < 0.01, \
            f"Yearly/Daily ratio {ratio_yearly_daily} != 365.25"
    
    # Yearly / Monthly should be ~12
    if monthly_cost > 0:
        ratio_yearly_monthly = yearly_cost / monthly_cost
        assert abs(ratio_yearly_monthly - 12) < 0.1, \
            f"Yearly/Monthly ratio {ratio_yearly_monthly} != 12"
