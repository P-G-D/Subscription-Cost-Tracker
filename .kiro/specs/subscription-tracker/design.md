# Design Document

## Overview

The Subscription Cost Tracker & Analytics Dashboard is a Python web application built with FastAPI that provides comprehensive subscription management and cost analytics. The system uses SQLite for data persistence and provides a REST API backend with a web-based frontend for visualization and interaction. The application calculates costs across multiple time intervals, tracks payment history, and provides interactive charts for spending analysis.

## Architecture

### High-Level Architecture

The application follows a layered architecture pattern:

```
┌─────────────────────────────────────┐
│         Frontend (HTML/JS)          │
│  - Dashboard UI                     │
│  - Interactive Charts (Chart.js)    │
│  - Forms & Controls                 │
└─────────────────────────────────────┘
                 │
                 │ HTTP/REST API
                 ▼
┌─────────────────────────────────────┐
│         FastAPI Application         │
│  - Route Handlers                   │
│  - Request Validation               │
│  - Response Formatting              │
└─────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────┐
│         Service Layer               │
│  - Business Logic                   │
│  - Cost Calculations                │
│  - Data Aggregation                 │
└─────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────┐
│         Repository Layer            │
│  - Database Operations              │
│  - Query Building                   │
│  - Transaction Management           │
└─────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────┐
│         SQLite Database             │
│  - Subscriptions                    │
│  - Transactions                     │
│  - Pause Periods                    │
└─────────────────────────────────────┘
```

### Technology Stack

- **Backend Framework**: FastAPI (modern, fast, with automatic API documentation)
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: HTML5, JavaScript, Chart.js for visualizations
- **Validation**: Pydantic models for request/response validation
- **Server**: Uvicorn ASGI server on port 8000

## Components and Interfaces

### 1. Data Models (SQLAlchemy ORM)

**Subscription Model**
```python
class Subscription:
    id: int (primary key)
    name: str
    price: Decimal
    interval_value: int
    interval_unit: str  # 'days', 'weeks', 'months', 'years'
    category: str (optional)
    payment_method: str (optional)
    currency: str (default 'INR')
    tax_rate: Decimal (optional, default 0)
    is_cancelled: bool (default False)
    cancellation_date: datetime (optional)
    cancellation_reason: str (optional)
    created_at: datetime
    updated_at: datetime
```

**Transaction Model**
```python
class Transaction:
    id: int (primary key)
    subscription_id: int (foreign key)
    date: datetime
    amount: Decimal
    created_at: datetime
```

**PausePeriod Model**
```python
class PausePeriod:
    id: int (primary key)
    subscription_id: int (foreign key)
    start_date: datetime
    end_date: datetime
    created_at: datetime
```

**TrialPeriod Model**
```python
class TrialPeriod:
    id: int (primary key)
    subscription_id: int (foreign key)
    start_date: datetime
    end_date: datetime
    created_at: datetime
```

### 2. Pydantic Schemas (Request/Response Validation)

**SubscriptionCreate**
- name: str
- price: float
- interval_value: int (>= 1)
- interval_unit: Literal['days', 'weeks', 'months', 'years']
- category: Optional[str]
- payment_method: Optional[str]
- currency: str (default 'INR')
- tax_rate: Optional[float] (0-100)

**SubscriptionUpdate**
- All fields optional, same types as SubscriptionCreate

**SubscriptionResponse**
- All Subscription fields
- daily_cost: float
- weekly_cost: float
- monthly_cost: float
- yearly_cost: float
- total_spent: float
- active_trial: Optional[TrialPeriodResponse]

**TransactionCreate**
- subscription_id: int
- date: datetime
- amount: float

**PausePeriodCreate**
- subscription_id: int
- start_date: datetime
- end_date: datetime

### 3. Repository Layer

**SubscriptionRepository**
- create(subscription_data) -> Subscription
- get_by_id(id) -> Subscription
- get_all(filters) -> List[Subscription]
- update(id, subscription_data) -> Subscription
- delete(id) -> bool
- search(query) -> List[Subscription]

**TransactionRepository**
- create(transaction_data) -> Transaction
- get_by_subscription(subscription_id) -> List[Transaction]
- get_by_date_range(start, end) -> List[Transaction]
- get_by_month(year, month) -> List[Transaction]
- get_by_year(year) -> List[Transaction]

**PausePeriodRepository**
- create(pause_data) -> PausePeriod
- get_by_subscription(subscription_id) -> List[PausePeriod]
- delete(id) -> bool

**TrialPeriodRepository**
- create(trial_data) -> TrialPeriod
- get_by_subscription(subscription_id) -> TrialPeriod
- get_active_trials() -> List[TrialPeriod]

### 4. Service Layer

**CostCalculationService**
- calculate_daily_cost(subscription, pause_periods) -> Decimal
- calculate_weekly_cost(subscription, pause_periods) -> Decimal
- calculate_monthly_cost(subscription, pause_periods) -> Decimal
- calculate_yearly_cost(subscription, pause_periods) -> Decimal
- calculate_total_spent(transactions) -> Decimal
- apply_tax(amount, tax_rate) -> Decimal

**AggregationService**
- get_total_daily_spend(subscriptions) -> Dict[str, Decimal]  # by currency
- get_total_weekly_spend(subscriptions) -> Dict[str, Decimal]
- get_total_monthly_spend(subscriptions) -> Dict[str, Decimal]
- get_total_yearly_spend(subscriptions) -> Dict[str, Decimal]
- get_spending_by_category() -> Dict[str, Decimal]

**ChartDataService**
- get_pie_chart_data() -> Dict  # spending per subscription
- get_bar_chart_data() -> Dict  # monthly cost per subscription
- get_trend_chart_data(start_date, end_date) -> Dict  # spending over time

**ExportService**
- generate_csv(subscriptions, transactions) -> str

### 5. API Endpoints

**Subscription Endpoints**
- POST /api/subscriptions - Create subscription
- GET /api/subscriptions - List all subscriptions (with filters)
- GET /api/subscriptions/{id} - Get subscription details
- PUT /api/subscriptions/{id} - Update subscription
- DELETE /api/subscriptions/{id} - Delete subscription
- GET /api/subscriptions/search?q={query} - Search subscriptions

**Transaction Endpoints**
- POST /api/transactions - Create transaction
- GET /api/transactions - List transactions (with filters)
- GET /api/transactions/subscription/{id} - Get transactions for subscription

**Pause Period Endpoints**
- POST /api/pause-periods - Create pause period
- GET /api/pause-periods/subscription/{id} - Get pause periods
- DELETE /api/pause-periods/{id} - Cancel pause period

**Trial Period Endpoints**
- POST /api/trial-periods - Create trial period
- GET /api/trial-periods/active - Get active trials

**Analytics Endpoints**
- GET /api/analytics/totals - Get aggregate spending totals
- GET /api/analytics/comparison - Compare subscriptions
- GET /api/analytics/charts/pie - Get pie chart data
- GET /api/analytics/charts/bar - Get bar chart data
- GET /api/analytics/charts/trend - Get trend chart data

**Export Endpoints**
- GET /api/export/csv - Export data as CSV

### 6. Frontend Components

**Dashboard Page**
- Subscription list with search/filter
- Add/Edit subscription forms
- Cost summary cards (daily, weekly, monthly, yearly totals)
- Three interactive charts (pie, bar, trend)

**Chart Components**
- Pie Chart: Spending distribution per subscription
- Bar Chart: Monthly cost comparison
- Trend Chart: Historical spending over time
- Interactive tooltips and click handlers

## Data Models

### Database Schema

```sql
CREATE TABLE subscriptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    interval_value INTEGER NOT NULL,
    interval_unit TEXT NOT NULL CHECK(interval_unit IN ('days', 'weeks', 'months', 'years')),
    category TEXT,
    payment_method TEXT,
    currency TEXT DEFAULT 'INR',
    tax_rate DECIMAL(5, 2) DEFAULT 0,
    is_cancelled BOOLEAN DEFAULT 0,
    cancellation_date DATETIME,
    cancellation_reason TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subscription_id INTEGER NOT NULL,
    date DATETIME NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (subscription_id) REFERENCES subscriptions(id) ON DELETE CASCADE
);

CREATE TABLE pause_periods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subscription_id INTEGER NOT NULL,
    start_date DATETIME NOT NULL,
    end_date DATETIME NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (subscription_id) REFERENCES subscriptions(id) ON DELETE CASCADE,
    CHECK(end_date > start_date)
);

CREATE TABLE trial_periods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subscription_id INTEGER NOT NULL,
    start_date DATETIME NOT NULL,
    end_date DATETIME NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (subscription_id) REFERENCES subscriptions(id) ON DELETE CASCADE,
    CHECK(end_date > start_date)
);

CREATE INDEX idx_transactions_subscription ON transactions(subscription_id);
CREATE INDEX idx_transactions_date ON transactions(date);
CREATE INDEX idx_pause_periods_subscription ON pause_periods(subscription_id);
CREATE INDEX idx_subscriptions_category ON subscriptions(category);
```

### Cost Calculation Logic

**Base Interval Conversion**
All costs are normalized to a daily rate first, then converted to other intervals:

```
days_per_year = 365.25 (accounting for leap years)
days_per_month = days_per_year / 12 ≈ 30.4375
days_per_week = 7

Daily cost calculation:
- If interval_unit = 'days': daily_cost = price / interval_value
- If interval_unit = 'weeks': daily_cost = price / (interval_value * 7)
- If interval_unit = 'months': daily_cost = price / (interval_value * 30.4375)
- If interval_unit = 'years': daily_cost = price / (interval_value * 365.25)

Other intervals:
- weekly_cost = daily_cost * 7
- monthly_cost = daily_cost * 30.4375
- yearly_cost = daily_cost * 365.25
```

**Pause Period Adjustment**
When calculating costs with pause periods:
1. Calculate the total paused days in the time period
2. Reduce the effective days by the paused days
3. Apply the daily rate to the effective days

**Tax Application**
```
pre_tax_cost = calculated_cost
post_tax_cost = pre_tax_cost * (1 + tax_rate / 100)
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Subscription creation round-trip
*For any* valid subscription data (name, price, interval value, interval unit), creating a subscription and then retrieving it should return all fields with their original values preserved.
**Validates: Requirements 1.1, 1.3**

### Property 2: Interval unit validation
*For any* string that is not 'days', 'weeks', 'months', or 'years', attempting to create a subscription with that interval unit should be rejected.
**Validates: Requirements 1.2**

### Property 3: Subscription retrieval completeness
*For any* set of created subscriptions, retrieving all subscriptions should return exactly the set of subscriptions that were created.
**Validates: Requirements 1.4**

### Property 4: Transaction creation round-trip
*For any* valid transaction data (subscription_id, date, amount), creating a transaction and then retrieving it should return all fields with their original values preserved.
**Validates: Requirements 2.1**

### Property 5: Transaction referential integrity
*For any* created transaction, the subscription_id must reference an existing subscription in the database.
**Validates: Requirements 2.2**

### Property 6: Transaction filtering by subscription
*For any* subscription, all transactions returned when filtering by that subscription should have a subscription_id matching the filter.
**Validates: Requirements 2.3**

### Property 7: Transaction filtering by month
*For any* month and year, all transactions returned when filtering by that month should have dates within that month.
**Validates: Requirements 2.4**

### Property 8: Transaction filtering by year
*For any* year, all transactions returned when filtering by that year should have dates within that year.
**Validates: Requirements 2.5**

### Property 9: Pause period creation round-trip
*For any* valid pause period data (subscription_id, start_date, end_date), creating a pause period and then retrieving it should return all fields with their original values preserved.
**Validates: Requirements 3.1**

### Property 10: Pause period cost exclusion
*For any* subscription with a pause period, the calculated cost for dates within the pause period should be zero.
**Validates: Requirements 3.2**

### Property 11: Pause period retrieval by subscription
*For any* subscription, all pause periods returned when filtering by that subscription should have a subscription_id matching the filter.
**Validates: Requirements 3.3**

### Property 12: Pause period cancellation restores costs
*For any* subscription with a pause period, deleting the pause period should restore cost calculations to the same values as if the pause period never existed.
**Validates: Requirements 3.4**

### Property 13: Daily cost calculation correctness
*For any* subscription, the daily cost should equal price / (interval_value * days_per_interval_unit), where days_per_interval_unit is 1 for days, 7 for weeks, 30.4375 for months, and 365.25 for years.
**Validates: Requirements 4.1**

### Property 14: Weekly cost calculation correctness
*For any* subscription, the weekly cost should equal daily_cost * 7.
**Validates: Requirements 4.2**

### Property 15: Monthly cost calculation correctness
*For any* subscription, the monthly cost should equal daily_cost * 30.4375.
**Validates: Requirements 4.3**

### Property 16: Yearly cost calculation correctness
*For any* subscription, the yearly cost should equal daily_cost * 365.25.
**Validates: Requirements 4.4**

### Property 17: Total daily spend aggregation
*For any* set of active subscriptions, the total daily spend should equal the sum of individual daily costs for all subscriptions.
**Validates: Requirements 5.1**

### Property 18: Total weekly spend aggregation
*For any* set of active subscriptions, the total weekly spend should equal the sum of individual weekly costs for all subscriptions.
**Validates: Requirements 5.2**

### Property 19: Total monthly spend aggregation
*For any* set of active subscriptions, the total monthly spend should equal the sum of individual monthly costs for all subscriptions.
**Validates: Requirements 5.3**

### Property 20: Total yearly spend aggregation
*For any* set of active subscriptions, the total yearly spend should equal the sum of individual yearly costs for all subscriptions.
**Validates: Requirements 5.4**

### Property 21: Historical spend calculation
*For any* subscription, the total historical spend should equal the sum of all transaction amounts associated with that subscription.
**Validates: Requirements 7.3**

### Property 22: Search result matching
*For any* search term, all subscriptions returned should have names containing the search term (case-insensitive).
**Validates: Requirements 8.1**

### Property 23: Transaction date range filtering
*For any* date range (start_date, end_date), all transactions returned should have dates within that range (inclusive).
**Validates: Requirements 8.3**

### Property 24: Category filtering
*For any* category, all subscriptions returned when filtering by that category should have their category field matching the filter.
**Validates: Requirements 8.4**

### Property 25: Subscription field update
*For any* subscription field (name, price, interval_value, interval_unit, category), updating that field should result in the new value being stored and retrievable.
**Validates: Requirements 9.3**

### Property 26: Trial period creation round-trip
*For any* valid trial period data (subscription_id, start_date, end_date), creating a trial period and then retrieving it should return all fields with their original values preserved.
**Validates: Requirements 10.2**

### Property 27: Active trial identification
*For any* subscription with a trial period where current_date is between start_date and end_date, the subscription should be identified as having an active trial.
**Validates: Requirements 10.5**

### Property 28: Subscription cancellation recording
*For any* subscription, when cancelled, the is_cancelled flag should be set to true and cancellation_date should be set to the current date.
**Validates: Requirements 11.1**

### Property 29: Cancelled subscription exclusion from active costs
*For any* cancelled subscription, it should not be included in aggregate cost calculations for active subscriptions.
**Validates: Requirements 11.4**

### Property 30: Tax calculation correctness
*For any* subscription with a tax rate, the post-tax cost should equal the pre-tax cost multiplied by (1 + tax_rate / 100).
**Validates: Requirements 14.2**

### Property 31: Currency grouping in aggregates
*For any* set of subscriptions with multiple currencies, aggregate totals should be grouped by currency with separate totals for each currency.
**Validates: Requirements 14.4**

### Property 32: Subscription update preserves transaction history
*For any* subscription with associated transactions, updating the subscription should not affect the transaction records or their linkage to the subscription.
**Validates: Requirements 15.1**

### Property 33: Price update triggers cost recalculation
*For any* subscription, updating the price should result in all cost metrics (daily, weekly, monthly, yearly) being recalculated based on the new price.
**Validates: Requirements 15.2**

### Property 34: Interval update triggers cost recalculation
*For any* subscription, updating the interval_value or interval_unit should result in all cost metrics being recalculated based on the new interval.
**Validates: Requirements 15.3**

### Property 35: Cascade delete on subscription removal
*For any* subscription with associated transactions and pause periods, deleting the subscription should also remove all associated transactions and pause periods.
**Validates: Requirements 15.4**

### Property 36: CSV export completeness
*For any* set of transactions, the CSV export should contain a row for each transaction with date, amount, and subscription name.
**Validates: Requirements 16.1**

### Property 37: CSV export includes metrics
*For any* set of subscriptions, the CSV export should include calculated metrics (daily, weekly, monthly, yearly costs) for each subscription.
**Validates: Requirements 16.2**

### Property 38: CSV format validity
*For any* generated CSV, parsing it as a CSV file should successfully extract all data with proper headers and values.
**Validates: Requirements 16.3**

## Error Handling

### Validation Errors
- **Invalid Input Data**: Return 400 Bad Request with detailed validation error messages
- **Negative Prices**: Reject with error message "Price must be a positive number"
- **Invalid Interval Units**: Reject with error message "Interval unit must be one of: days, weeks, months, years"
- **Invalid Date Ranges**: Reject pause periods where end_date <= start_date with error message "End date must be after start date"
- **Missing Required Fields**: Return specific error for each missing field

### Database Errors
- **Connection Failures**: Log error, return 503 Service Unavailable
- **Constraint Violations**: Return 400 Bad Request with explanation
- **Foreign Key Violations**: Return 400 Bad Request indicating referenced entity doesn't exist

### Not Found Errors
- **Non-existent Subscription**: Return 404 Not Found with message "Subscription not found"
- **Non-existent Transaction**: Return 404 Not Found with message "Transaction not found"
- **Non-existent Pause Period**: Return 404 Not Found with message "Pause period not found"

### Business Logic Errors
- **Empty Export**: Return 200 OK with informative message instead of empty file
- **Expired Trials**: Display notification on dashboard (not an error, but informational)

### Error Response Format
All errors follow consistent JSON format:
```json
{
    "error": "Error type",
    "message": "Human-readable error message",
    "details": {
        "field": "specific field error"
    }
}
```

## Testing Strategy

### Unit Testing
The application will use **pytest** as the testing framework. Unit tests will cover:

- **Model Validation**: Test Pydantic schema validation for all input models
- **Cost Calculation Functions**: Test individual calculation functions with known inputs
- **Repository Methods**: Test CRUD operations with in-memory SQLite database
- **Service Layer Logic**: Test business logic with mocked repositories
- **API Endpoints**: Test FastAPI routes with TestClient
- **Edge Cases**: Empty inputs, boundary values, invalid data

### Property-Based Testing
The application will use **Hypothesis** for property-based testing. This library will generate random test data to verify properties hold across all inputs.

**Configuration**: Each property-based test will run a minimum of 100 iterations to ensure thorough coverage.

**Test Tagging**: Each property-based test will include a comment tag in the format:
```python
# Feature: subscription-tracker, Property {number}: {property_text}
```

**Property Test Coverage**:
- Each correctness property listed in the Correctness Properties section will be implemented as a single property-based test
- Tests will use Hypothesis strategies to generate random subscriptions, transactions, dates, and other data
- Tests will verify mathematical properties (cost calculations, aggregations)
- Tests will verify data integrity properties (round-trips, referential integrity)
- Tests will verify filtering and search properties

**Example Property Test Structure**:
```python
from hypothesis import given, strategies as st

# Feature: subscription-tracker, Property 1: Subscription creation round-trip
@given(st.text(min_size=1), st.decimals(min_value=0.01), 
       st.integers(min_value=1), st.sampled_from(['days', 'weeks', 'months', 'years']))
def test_subscription_creation_roundtrip(name, price, interval_value, interval_unit):
    # Create subscription
    subscription = create_subscription(name, price, interval_value, interval_unit)
    # Retrieve subscription
    retrieved = get_subscription(subscription.id)
    # Verify all fields match
    assert retrieved.name == name
    assert retrieved.price == price
    assert retrieved.interval_value == interval_value
    assert retrieved.interval_unit == interval_unit
```

### Integration Testing
- Test complete workflows: create subscription → add transactions → calculate costs → export CSV
- Test database migrations and schema initialization
- Test API endpoint chains

### Manual Testing
- Visual verification of charts and dashboard
- User interaction flows (forms, buttons, filters)
- Browser compatibility testing

## Implementation Notes

### Dependencies (requirements.txt)
```
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
pydantic==2.5.0
python-multipart==0.0.6
pytest==7.4.3
hypothesis==6.92.1
```

### Project Structure
```
subscription-tracker/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app initialization
│   ├── database.py          # Database connection and session
│   ├── models/              # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── subscription.py
│   │   ├── transaction.py
│   │   ├── pause_period.py
│   │   └── trial_period.py
│   ├── schemas/             # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── subscription.py
│   │   ├── transaction.py
│   │   ├── pause_period.py
│   │   └── trial_period.py
│   ├── repositories/        # Data access layer
│   │   ├── __init__.py
│   │   ├── subscription.py
│   │   ├── transaction.py
│   │   ├── pause_period.py
│   │   └── trial_period.py
│   ├── services/            # Business logic
│   │   ├── __init__.py
│   │   ├── cost_calculation.py
│   │   ├── aggregation.py
│   │   ├── chart_data.py
│   │   └── export.py
│   ├── routers/             # API endpoints
│   │   ├── __init__.py
│   │   ├── subscriptions.py
│   │   ├── transactions.py
│   │   ├── pause_periods.py
│   │   ├── trial_periods.py
│   │   ├── analytics.py
│   │   └── export.py
│   └── static/              # Frontend files
│       ├── index.html
│       ├── styles.css
│       └── app.js
├── tests/
│   ├── __init__.py
│   ├── test_models.py
│   ├── test_repositories.py
│   ├── test_services.py
│   ├── test_api.py
│   └── test_properties.py   # Property-based tests
├── requirements.txt
├── README.md
└── subscription_tracker.db  # SQLite database (created at runtime)
```

### Database Initialization
On application startup, the system will:
1. Check if database file exists
2. If not, create database file
3. Run SQLAlchemy metadata.create_all() to create tables
4. Initialize with empty state

### Frontend Technology
- **HTML5/CSS3**: Responsive layout
- **Vanilla JavaScript**: Minimal dependencies
- **Chart.js**: For pie, bar, and line charts
- **Fetch API**: For REST API calls

### Deployment
- Run with: `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- Virtual environment setup: `python -m venv venv && source venv/bin/activate`
- Install dependencies: `pip install -r requirements.txt`
