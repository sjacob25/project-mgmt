# Implementation Plan

- [x] 1. Set up project structure and database foundation
  - Create Flask application structure with proper package organization
  - Set up psycopg2 connection pooling and database utilities
  - Create SQL migration scripts for all database tables
  - Configure environment variables and application config
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_

- [x] 1.1 Initialize Flask project structure
  - Create directory structure (app/, tests/, migrations/)
  - Set up __init__.py files for proper package imports
  - Create requirements.txt with Flask, psycopg2, Flask-RESTX dependencies
  - Create .env.example with database connection template
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_

- [x] 1.2 Implement database connection pooling
  - Write db/connection.py with ThreadedConnectionPool
  - Implement context managers for connection and cursor management
  - Add connection pool initialization function
  - _Requirements: 12.1, 12.2, 12.3_

- [x] 1.3 Create database schema migration scripts
  - Write 001_initial_schema.sql with all table definitions (tenancies, unit_configs, unit_resource_mappings, budgets, budget_transactions, allocations)
  - Write 002_add_indexes.sql with all index definitions
  - Create migration_runner.py to execute SQL scripts
  - _Requirements: 1.1, 1.2, 4.1, 9.1_

- [x] 1.4 Set up application configuration
  - Create config.py with Config, DevelopmentConfig, ProductionConfig classes
  - Add database URL configuration
  - Add Flask app initialization in app/__init__.py
  - _Requirements: 1.1, 1.2_

- [x] 2. Implement base repository pattern and utilities
  - Create BaseRepository with common database operations
  - Implement exception classes for error handling
  - Create utility functions for data validation
  - _Requirements: 12.1, 12.2, 12.3, 12.4_

- [x] 2.1 Create BaseRepository class
  - Implement execute_query method for SELECT operations
  - Implement execute_one method for single row queries
  - Implement execute_transaction method for atomic operations
  - Add proper error handling and connection management
  - _Requirements: 12.1, 12.2, 12.3_

- [x] 2.2 Implement exception hierarchy
  - Create TenancyManagementException base class
  - Implement ResourceNotFoundException, ValidationException, InsufficientBudgetException
  - Implement DuplicateResourceException, ExternalSystemException
  - _Requirements: 1.5, 4.5, 5.2, 9.2_

- [x] 2.3 Create validation utilities
  - Implement input validation functions for tenancy fields
  - Add validation for budget amounts and quantities
  - Create helper functions for JSONB metadata validation
  - _Requirements: 1.5, 3.4, 4.5_

- [ ] 3. Implement tenancy management
  - Create TenancyRepository for database operations
  - Implement TenancyService with external system integration
  - Create tenancy API routes (POST, GET, PUT)
  - Add request/response schemas
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 2.1, 2.2, 2.3, 2.4, 3.1, 3.2, 3.3, 3.4_

- [ ] 3.1 Create TenancyRepository
  - Implement create method with parameterized INSERT query
  - Implement get_by_id method to retrieve tenancy by ID
  - Implement get_by_name method to retrieve tenancy by name
  - Implement get_all method with pagination support
  - Implement update method for updating tenancy fields
  - _Requirements: 1.2, 2.1, 2.2, 3.2, 3.3_

- [ ] 3.2 Implement TenancyService
  - Create create_tenancy method with external system integration placeholders
  - Implement _register_ownership and _register_access_control placeholder methods
  - Add get_tenancy_by_id and get_all_tenancies methods
  - Implement update_tenancy method with validation
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 3.1, 3.2, 3.3, 3.4_

- [ ] 3.3 Create tenancy API routes
  - Implement POST /api/tenancy endpoint for creation
  - Implement GET /api/tenancy endpoint for listing all tenancies
  - Implement GET /api/tenancy/{id} endpoint for single tenancy
  - Implement PUT /api/tenancy/{id} endpoint for updates
  - Add proper error handling and status codes
  - _Requirements: 1.1, 1.2, 1.5, 2.1, 2.2, 2.3, 2.4, 3.1, 3.2, 3.3, 3.4_

- [ ] 3.4 Create tenancy schemas
  - Define request schema for tenancy creation
  - Define response schema for tenancy data
  - Add schema for tenancy update requests
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 3.4_

- [ ] 4. Implement unit configuration management
  - Create UnitRepository for tier configuration operations
  - Implement UnitService for business logic
  - Create unit API routes (GET, POST)
  - Add schemas for unit configuration
  - _Requirements: 8.1, 8.2, 8.3, 8.4, 13.2, 13.3, 13.4_

- [ ] 4.1 Create UnitRepository
  - Implement create_unit_config method for tier definitions
  - Implement get_by_tier_name method to retrieve tier by name
  - Implement get_all_units method to list all tiers
  - Implement create_resource_mapping method for tier composition
  - Implement get_resource_mappings method to retrieve tier resources
  - _Requirements: 8.2, 8.3_

- [ ] 4.2 Implement UnitService
  - Create define_tier_composition method to set up tier resources
  - Implement get_tier_composition method to retrieve tier details
  - Add get_all_tiers method for listing
  - _Requirements: 8.1, 8.2, 8.3, 8.4_

- [ ] 4.3 Create unit API routes
  - Implement GET /api/tier endpoint for listing all tiers
  - Implement GET /api/tier/{tier_name}/composition endpoint
  - Implement POST /api/tier/{tier_name}/composition endpoint
  - _Requirements: 8.1, 8.2, 8.3, 8.4_

- [ ] 4.4 Create unit schemas
  - Define schema for tier composition request
  - Define schema for tier composition response
  - Add schema for tier list response
  - _Requirements: 8.1, 8.2, 8.3_

- [ ] 5. Implement budget management
  - Create BudgetRepository for budget operations
  - Implement BudgetService with transaction handling
  - Create budget API routes (POST, GET, DELETE)
  - Add schemas for budget operations
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 5.1, 5.2, 5.3, 5.4, 6.1, 6.2, 6.3, 6.4, 7.1, 7.2, 7.3, 7.4, 12.1, 12.2, 12.3, 12.4_

- [ ] 5.1 Create BudgetRepository
  - Implement create_or_update_budget method for budget records
  - Implement get_by_tenancy_and_tier method to retrieve budget
  - Implement update_balance method for atomic balance updates
  - Implement create_transaction method for audit trail
  - Implement get_transactions_by_budget method for history
  - Implement get_budgets_by_tenancy method for tenancy budgets
  - _Requirements: 4.2, 4.3, 5.3, 6.2, 6.3, 7.3, 12.3_

- [ ] 5.2 Implement BudgetService
  - Create add_budget method with transaction creation
  - Implement transfer_budget method with atomic operations
  - Add unallocate_budget method for budget removal
  - Implement get_tenancy_budget method with transaction history
  - Add get_all_budgets method for listing
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 5.1, 5.2, 5.3, 5.4, 6.1, 6.2, 6.3, 6.4, 7.1, 7.2, 7.3, 7.4, 12.1, 12.2, 12.3_

- [ ] 5.3 Create budget API routes
  - Implement POST /api/budget endpoint for adding budget
  - Implement POST /api/budget/transfer endpoint for transfers
  - Implement DELETE /api/budget/{id} endpoint for unallocation
  - Implement GET /api/budget/tenancy/{id} endpoint for tenancy budget
  - Implement GET /api/budget endpoint for all budgets
  - _Requirements: 4.1, 4.4, 5.1, 5.2, 5.3, 5.4, 6.1, 6.2, 6.3, 6.4, 7.1, 7.2, 7.3, 7.4_

- [ ] 5.4 Create budget schemas
  - Define schema for add budget request
  - Define schema for transfer budget request
  - Add schema for budget response with transaction history
  - _Requirements: 4.1, 4.2, 4.3, 5.1, 6.1, 7.1_

- [ ] 6. Implement allocation management
  - Create AllocationRepository for allocation operations
  - Implement AllocationService with budget deduction logic
  - Create allocation API routes (POST, GET, DELETE)
  - Add schemas for allocation operations
  - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 10.1, 10.2, 10.3, 10.4, 11.1, 11.2, 11.3, 11.4, 12.1, 12.2, 12.3_

- [ ] 6.1 Create AllocationRepository
  - Implement create_allocation method with INSERT query
  - Implement get_by_id method to retrieve allocation
  - Implement get_by_tenancy method for tenancy allocations
  - Implement get_all method with status filtering
  - Implement soft_delete method to mark allocation as deleted
  - _Requirements: 9.4, 10.1, 10.2, 10.3, 11.1, 11.2_

- [ ] 6.2 Implement AllocationService
  - Create create_allocation method with budget validation and deduction
  - Implement delete_allocation method with budget return
  - Add get_tenancy_allocations method with aggregation
  - Implement get_all_allocations method with filtering
  - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 10.1, 10.2, 10.3, 10.4, 11.1, 11.2, 11.3, 11.4, 12.1, 12.3_

- [ ] 6.3 Create allocation API routes
  - Implement POST /api/allocation endpoint for creation
  - Implement GET /api/allocation endpoint for listing all
  - Implement GET /api/allocation/tenancy/{id} endpoint
  - Implement DELETE /api/allocation/{id} endpoint
  - _Requirements: 9.1, 9.2, 9.5, 10.1, 10.2, 10.3, 10.4, 11.1, 11.3_

- [ ] 6.4 Create allocation schemas
  - Define schema for allocation creation request
  - Define schema for allocation response
  - Add schema for allocation list response
  - _Requirements: 9.1, 9.5, 10.1, 10.3_

- [ ] 7. Implement error handling and API documentation
  - Register Flask error handlers for all exception types
  - Set up Flask-RESTX for Swagger documentation
  - Add health check endpoint
  - Create run.py entry point
  - _Requirements: 1.5, 2.3, 3.4, 4.5, 5.2, 9.2, 11.3_

- [-] 7.1 Register error handlers
  - Create error handler for ResourceNotFoundException (404)
  - Create error handler for ValidationException (400)
  - Create error handler for InsufficientBudgetException (400)
  - Create error handler for DuplicateResourceException (409)
  - Create error handler for ExternalSystemException (503)
  - Add generic exception handler for unexpected errors (500)
  - _Requirements: 1.5, 2.3, 3.4, 4.5, 5.2, 9.2, 11.3_

- [ ] 7.2 Set up Flask-RESTX for API documentation
  - Configure Flask-RESTX namespaces for each resource
  - Add Swagger UI endpoint at /api/docs
  - Document all API endpoints with request/response models
  - _Requirements: 13.1, 13.2, 13.3, 13.4_

- [ ] 7.3 Create health check and entry point
  - Implement GET /health endpoint with database connectivity check
  - Create run.py with Flask app initialization
  - Add database pool initialization on app startup
  - _Requirements: 1.1, 1.2, 12.1_

- [ ] 8. Seed initial data and create setup script
  - Create script to seed unit_configs with tier definitions
  - Add seed data for tier resource mappings
  - Create setup script to run migrations and seed data
  - _Requirements: 8.2, 8.3, 13.2, 13.3_

- [ ] 8.1 Create seed data script
  - Write script to insert Storage Tier 1, Storage Tier 2, Compute Tier 1, Compute Tier 2
  - Add resource mappings (e.g., Storage Tier 1: HDFS 10, S3 1)
  - Make script idempotent to avoid duplicate inserts
  - _Requirements: 8.2, 8.3_

- [ ] 8.2 Create setup script
  - Write setup.py to run migration scripts in order
  - Add seed data execution after migrations
  - Include database connection validation
  - _Requirements: 1.1, 1.2, 8.2_
