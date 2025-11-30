# Implementation Plan

- [x] 1. Set up project structure and database foundation
  - Create directory structure for app, models, schemas, repositories, services, routers, static, and tests
  - Set up requirements.txt with FastAPI, SQLAlchemy, Pydantic, pytest, hypothesis
  - Initialize database connection and session management
  - _Requirements: 18.1, 18.2, 18.3, 18.4_

- [x] 2. Implement core data models
  - [x] 2.1 Create Subscription model with all fields
    - Implement SQLAlchemy model with name, price, interval_value, interval_unit, category, payment_method, currency, tax_rate, cancellation fields
    - _Requirements: 1.1, 1.2, 1.3_
  
  - [x] 2.2 Create Transaction model
    - Implement SQLAlchemy model with subscription_id foreign key, date, amount
    - _Requirements: 2.1, 2.2_
  
  - [x] 2.3 Create PausePeriod model
    - Implement SQLAlchemy model with subscription_id foreign key, start_date, end_date
    - Add CHECK constraint for end_date > start_date
    - _Requirements: 3.1_

- [x] 3. Implement Pydantic schemas for validation
  - [x] 3.1 Create subscription schemas
    - SubscriptionCreate, SubscriptionUpdate, SubscriptionResponse with validation
    - _Requirements: 1.1, 1.2, 17.1, 17.2, 17.3_
  
  - [x] 3.2 Create transaction schemas
    - TransactionCreate, TransactionResponse
    - _Requirements: 2.1_
  
  - [x] 3.3 Create pause period schemas
    - PausePeriodCreate, PausePeriodResponse with date validation
    - _Requirements: 3.1, 17.6_

- [x] 4. Implement repository layer
  - [x] 4.1 Create SubscriptionRepository
    - Implement CRUD operations, search, filtering by category
    - _Requirements: 1.1, 1.4, 8.1, 8.4, 15.1, 15.2, 15.3, 15.4_
  
  - [x] 4.2 Create TransactionRepository
    - Implement create, get by subscription, filter by date range, month, year
    - _Requirements: 2.1, 2.3, 2.4, 2.5, 8.2, 8.3_
  
  - [x] 4.3 Create PausePeriodRepository
    - Implement create, get by subscription, delete
    - _Requirements: 3.1, 3.3, 3.4_

- [x] 5. Implement cost calculation service
  - [x] 5.1 Create CostCalculationService
    - Implement daily, weekly, monthly, yearly cost calculations
    - Implement pause period adjustment logic
    - Implement tax calculation
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 14.2_

- [x] 6. Implement aggregation service
  - [x] 6.1 Create AggregationService
    - Implement total daily, weekly, monthly, yearly spend calculations
    - Implement currency grouping
    - Implement category-based aggregation
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 14.4_

- [x] 7. Implement chart data service
  - [x] 7.1 Create ChartDataService
    - Implement pie chart data generation (spending per subscription)
    - Implement bar chart data generation (monthly cost per subscription)
    - Implement trend chart data generation (spending over time)
    - _Requirements: 6.1, 6.2, 6.3, 6.4_

- [x] 8. Implement export service
  - [x] 8.1 Create ExportService
    - Implement CSV generation with transactions and metrics
    - Handle empty data case
    - _Requirements: 16.1, 16.2, 16.3, 17.7_

- [x] 9. Implement API routers
  - [x] 9.1 Create subscriptions router
    - POST /api/subscriptions/ (create)
    - GET /api/subscriptions/ (list with filters)
    - GET /api/subscriptions/{id} (get one)
    - PUT /api/subscriptions/{id} (update)
    - DELETE /api/subscriptions/{id} (delete with confirmation)
    - GET /api/subscriptions/search (search by name)
    - _Requirements: 1.1, 1.4, 8.1, 15.1, 15.2, 15.3, 15.4, 15.5_
  
  - [x] 9.2 Create transactions router
    - POST /api/transactions/ (create)
    - GET /api/transactions/ (list with filters)
    - GET /api/transactions/subscription/{id} (get by subscription)
    - _Requirements: 2.1, 2.3, 2.4, 2.5, 8.2, 8.3_
  
  - [x] 9.3 Create pause periods router
    - POST /api/pause-periods/ (create)
    - GET /api/pause-periods/subscription/{id} (get by subscription)
    - DELETE /api/pause-periods/{id} (cancel)
    - _Requirements: 3.1, 3.3, 3.4_
  
  - [x] 9.4 Create analytics router
    - GET /api/analytics/totals (aggregate totals)
    - GET /api/analytics/comparison (compare subscriptions)
    - GET /api/analytics/charts/pie (pie chart data)
    - GET /api/analytics/charts/bar (bar chart data)
    - GET /api/analytics/charts/trend (trend chart data)
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 6.1, 6.2, 6.3, 7.1, 7.2, 7.3, 7.4, 7.5, 12.1, 12.2, 12.3_
  
  - [x] 9.5 Create export router
    - GET /api/export/csv (export CSV)
    - _Requirements: 16.1, 16.2, 16.3_

- [x] 10. Implement frontend
  - [x] 10.1 Create HTML structure
    - Dashboard layout with subscription list, forms, charts
    - _Requirements: 6.1, 6.2, 6.3_
  
  - [x] 10.2 Create CSS styling
    - Responsive design, form styling, chart containers
  
  - [x] 10.3 Create JavaScript application
    - API integration with fetch
    - Chart.js integration for pie, bar, and trend charts
    - Form handling for create/update/delete operations
    - Search and filter functionality
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 8.1, 13.1, 13.2, 13.3, 13.4_

- [x] 11. Implement error handling
  - [x] 11.1 Add validation error handling
    - Handle invalid input data with clear messages
    - _Requirements: 17.1, 17.2, 17.3, 17.6_
  
  - [x] 11.2 Add database error handling
    - Handle connection failures, constraint violations
    - _Requirements: 17.4_
  
  - [x] 11.3 Add not found error handling
    - Handle non-existent resources
    - _Requirements: 17.5_

- [x] 12. Implement comprehensive test suite



  - [x] 12.1 Write property-based tests for data integrity


    - [ ]* 12.1.1 Property 1: Subscription creation round-trip
      - **Property 1: Subscription creation round-trip**
      - **Validates: Requirements 1.1, 1.3**
    
    - [ ]* 12.1.2 Property 2: Invalid interval unit rejection
      - **Property 2: Invalid interval unit rejection**
      - **Validates: Requirements 1.2**
    
    - [ ]* 12.1.3 Property 3: Subscription retrieval completeness
      - **Property 3: Subscription retrieval completeness**
      - **Validates: Requirements 1.4**
    
    - [ ]* 12.1.4 Property 4: Transaction creation with referential integrity
      - **Property 4: Transaction creation with referential integrity**
      - **Validates: Requirements 2.1, 2.2**
    
    - [ ]* 12.1.5 Property 5: Transaction filtering by subscription
      - **Property 5: Transaction filtering by subscription**
      - **Validates: Requirements 2.3**
    
    - [ ]* 12.1.6 Property 6: Transaction filtering by month
      - **Property 6: Transaction filtering by month**
      - **Validates: Requirements 2.4**
    
    - [ ]* 12.1.7 Property 7: Transaction filtering by year
      - **Property 7: Transaction filtering by year**
      - **Validates: Requirements 2.5**
    
    - [ ]* 12.1.8 Property 8: Pause period creation round-trip
      - **Property 8: Pause period creation round-trip**
      - **Validates: Requirements 3.1**
    
    - [ ]* 12.1.9 Property 11: Pause period cancellation restores costs
      - **Property 11: Pause period cancellation restores costs**
      - **Validates: Requirements 3.4, 3.5**
  
  - [x] 12.2 Write property-based tests for cost calculations

    - [ ]* 12.2.1 Property 12: Daily cost calculation correctness
      - **Property 12: Daily cost calculation correctness**
      - **Validates: Requirements 4.1**
    
    - [ ]* 12.2.2 Property 13: Weekly cost calculation correctness
      - **Property 13: Weekly cost calculation correctness**
      - **Validates: Requirements 4.2**
    
    - [ ]* 12.2.3 Property 14: Monthly cost calculation correctness
      - **Property 14: Monthly cost calculation correctness**
      - **Validates: Requirements 4.3**
    
    - [ ]* 12.2.4 Property 15: Yearly cost calculation correctness
      - **Property 15: Yearly cost calculation correctness**
      - **Validates: Requirements 4.4**
    
    - [ ]* 12.2.5 Property 16: Pause period adjustment in cost calculations
      - **Property 16: Pause period adjustment in cost calculations**
      - **Validates: Requirements 4.5**
    
    - [ ]* 12.2.6 Property 38: Tax calculation correctness
      - **Property 38: Tax calculation correctness**
      - **Validates: Requirements 14.2**
    
    - [ ]* 12.2.7 Property 37: Multi-interval cost comparison consistency
      - **Property 37: Multi-interval cost comparison consistency**
      - **Validates: Requirements 12.1, 12.2**
  
  - [x] 12.3 Write property-based tests for aggregations

    - [ ]* 12.3.1 Property 17: Total daily spend aggregation
      - **Property 17: Total daily spend aggregation**
      - **Validates: Requirements 5.1**
    
    - [ ]* 12.3.2 Property 18: Total weekly spend aggregation
      - **Property 18: Total weekly spend aggregation**
      - **Validates: Requirements 5.2**
    
    - [ ]* 12.3.3 Property 19: Total monthly spend aggregation
      - **Property 19: Total monthly spend aggregation**
      - **Validates: Requirements 5.3**
    
    - [ ]* 12.3.4 Property 20: Total yearly spend aggregation
      - **Property 20: Total yearly spend aggregation**
      - **Validates: Requirements 5.4**
    
    - [ ]* 12.3.5 Property 23: Historical spend calculation
      - **Property 23: Historical spend calculation**
      - **Validates: Requirements 7.3**
    
    - [ ]* 12.3.6 Property 40: Currency grouping in aggregates
      - **Property 40: Currency grouping in aggregates**
      - **Validates: Requirements 14.4**
  
  - [x] 12.4 Write property-based tests for search and filtering

    - [ ]* 12.4.1 Property 24: Search result matching
      - **Property 24: Search result matching**
      - **Validates: Requirements 8.1**
    
    - [ ]* 12.4.2 Property 26: Transaction date range filtering
      - **Property 26: Transaction date range filtering**
      - **Validates: Requirements 8.3**
    
    - [ ]* 12.4.3 Property 27: Category filtering
      - **Property 27: Category filtering**
      - **Validates: Requirements 8.4**
  
  - [x] 12.5 Write property-based tests for updates and deletes

    - [ ]* 12.5.1 Property 42: Subscription name update preserves history
      - **Property 42: Subscription name update preserves history**
      - **Validates: Requirements 15.1**
    
    - [ ]* 12.5.2 Property 43: Price update triggers cost recalculation
      - **Property 43: Price update triggers cost recalculation**
      - **Validates: Requirements 15.2**
    
    - [ ]* 12.5.3 Property 44: Interval update triggers cost recalculation
      - **Property 44: Interval update triggers cost recalculation**
      - **Validates: Requirements 15.3**
    
    - [ ]* 12.5.4 Property 45: Cascade delete on subscription removal
      - **Property 45: Cascade delete on subscription removal**
      - **Validates: Requirements 15.4**
  
  - [x] 12.6 Write property-based tests for CSV export

    - [ ]* 12.6.1 Property 46: CSV export completeness
      - **Property 46: CSV export completeness**
      - **Validates: Requirements 16.1**
    
    - [ ]* 12.6.2 Property 47: CSV export includes metrics
      - **Property 47: CSV export includes metrics**
      - **Validates: Requirements 16.2**
    
    - [ ]* 12.6.3 Property 48: CSV format validity
      - **Property 48: CSV format validity**
      - **Validates: Requirements 16.3**
  
  - [x] 12.7 Write property-based tests for error handling

    - [ ]* 12.7.1 Property 49: Negative price rejection
      - **Property 49: Negative price rejection**
      - **Validates: Requirements 17.2**
    
    - [ ]* 12.7.2 Property 50: Invalid interval unit rejection with clear message
      - **Property 50: Invalid interval unit rejection with clear message**
      - **Validates: Requirements 17.3**
    
    - [ ]* 12.7.3 Property 51: Invalid pause period rejection
      - **Property 51: Invalid pause period rejection**
      - **Validates: Requirements 17.6**
  
  - [ ]* 12.8 Write unit tests for services
    - Test cost calculation edge cases
    - Test aggregation with empty data
    - Test chart data generation
    - Test CSV export formatting
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 5.1, 5.2, 5.3, 5.4, 6.1, 6.2, 6.3, 16.1, 16.2, 16.3_
  
  - [ ]* 12.9 Write unit tests for repositories
    - Test CRUD operations
    - Test filtering and search
    - Test error conditions
    - _Requirements: 1.1, 1.4, 2.1, 2.3, 3.1, 3.3, 8.1, 8.2, 8.3, 8.4_
  
  - [ ]* 12.10 Write integration tests
    - Test complete workflows (create subscription → add transactions → calculate costs → export)
    - Test API endpoint chains
    - _Requirements: All_

- [x] 13. Final integration and documentation
  - [x] 13.1 Create README with setup instructions
    - Document installation, running, and usage
  
  - [x] 13.2 Verify all endpoints work correctly
    - Manual testing of all API endpoints
  
  - [x] 13.3 Verify frontend functionality
    - Test all UI interactions and chart updates
