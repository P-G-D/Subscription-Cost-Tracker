# Subscription Cost Tracker & Analytics Dashboard

A Python web application built with FastAPI for tracking recurring subscription payments and analyzing spending patterns.

## Features

- Track subscriptions with custom intervals (days, weeks, months, years)
- Record payment transactions
- Define pause periods for subscriptions
- Calculate costs across multiple time intervals (daily, weekly, monthly, yearly)
- Aggregate spending totals
- Interactive charts (pie, bar, trend)
- Search and filter subscriptions
- Export data as CSV
- Support for multiple currencies and tax rates
- Trial period tracking
- Subscription cancellation with reasons

## Installation

1. Create a virtual environment:
```bash
python -m venv venv
```

2. Activate the virtual environment:
- Windows: `venv\Scripts\activate`
- Linux/Mac: `source venv/bin/activate`

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

Start the server:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The application will be available at:
- Web Interface: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Alternative API Docs: http://localhost:8000/redoc

## API Endpoints

### Subscriptions
- `POST /api/subscriptions/` - Create subscription
- `GET /api/subscriptions/` - List all subscriptions
- `GET /api/subscriptions/{id}` - Get subscription details
- `PUT /api/subscriptions/{id}` - Update subscription
- `DELETE /api/subscriptions/{id}` - Delete subscription
- `GET /api/subscriptions/search?q={query}` - Search subscriptions
- `POST /api/subscriptions/{id}/cancel` - Cancel subscription

### Transactions
- `POST /api/transactions/` - Create transaction
- `GET /api/transactions/` - List transactions
- `GET /api/transactions/subscription/{id}` - Get transactions for subscription

### Pause Periods
- `POST /api/pause-periods/` - Create pause period
- `GET /api/pause-periods/subscription/{id}` - Get pause periods
- `DELETE /api/pause-periods/{id}` - Delete pause period

### Trial Periods
- `POST /api/trial-periods/` - Create trial period
- `GET /api/trial-periods/active` - Get active trials

### Analytics
- `GET /api/analytics/totals` - Get aggregate spending totals
- `GET /api/analytics/comparison` - Compare subscriptions
- `GET /api/analytics/charts/pie` - Get pie chart data
- `GET /api/analytics/charts/bar` - Get bar chart data
- `GET /api/analytics/charts/trend` - Get trend chart data

### Export
- `GET /api/export/csv` - Export data as CSV

## Database

The application uses SQLite with the database file `subscription_tracker.db` created automatically on first run.

## Project Structure

```
subscription-tracker/
├── app/
│   ├── models/          # SQLAlchemy models
│   ├── schemas/         # Pydantic schemas
│   ├── repositories/    # Data access layer
│   ├── services/        # Business logic
│   ├── routers/         # API endpoints
│   ├── static/          # Frontend files
│   ├── database.py      # Database configuration
│   └── main.py          # FastAPI app
├── tests/               # Test suite
├── requirements.txt     # Dependencies
└── README.md
```

## Cost Calculation

Costs are normalized to daily rates and then converted:
- Daily cost = price / (interval_value * days_per_interval_unit)
- Weekly cost = daily_cost * 7
- Monthly cost = daily_cost * 30.4375
- Yearly cost = daily_cost * 365.25

Tax is applied as: post_tax_cost = pre_tax_cost * (1 + tax_rate / 100)
