# Design Document

## Overview

The Tenancy Management System is a Flask-based REST API that provides resource management capabilities for a multi-tenant platform. The system manages three core entities: Tenancies (project workspaces), Budgets (purchased resource units), and Allocations (provisioned resources). It abstracts underlying storage technologies (HDFS, S3, Kafka) and compute technologies (Spark, Trino, Flink) into tiered units, providing a simplified interface for resource management.

### Technology Stack

- **Backend Framework**: Flask (Python)
- **Database**: PostgreSQL 12+
- **Database Driver**: psycopg2
- **API Documentation**: Flask-RESTX (Swagger/OpenAPI)
- **Authentication**: IAM (just add placeholders for this, custom implemenation will be done for this)

### Design Principles

1. **RESTful API Design**: Follow REST conventions for resource naming and HTTP methods
2. **Database Transactions**: Ensure ACID properties for budget and allocation operations using psycopg2 connection management
3. **Extensibility**: Support future resource types through flexible schema design
4. **Separation of Concerns**: Clear separation between API, business logic, and data layers
5. **Direct SQL**: Use parameterized queries with psycopg2 for performance and control
6. **Connection Pooling**: Implement connection pooling for efficient database access

## Architecture

### High-Level Architecture

```
┌─────────────────┐
│   UI / Clients  │
└────────┬────────┘
         │ HTTP/JSON
         ▼
┌─────────────────────────────────────┐
│         Flask REST API              │
│  ┌─────────────────────────────┐   │
│  │   API Layer (Routes)        │   │
│  └──────────┬──────────────────┘   │
│             │                       │
│  ┌──────────▼──────────────────┐   │
│  │   Service Layer (Business)  │   │
│  └──────────┬──────────────────┘   │
│             │                       │
│  ┌──────────▼──────────────────┐   │
│  │   Repository Layer (Data)   │   │
│  └──────────┬──────────────────┘   │
└─────────────┼───────────────────────┘
              │ psycopg2
              ▼
┌─────────────────────────────────────┐
│       PostgreSQL Database           │
│  ┌─────────────────────────────┐   │
│  │  Tables: tenancies, budgets,│   │
│  │  allocations, tier_configs  │   │
│  └─────────────────────────────┘   │
└─────────────────────────────────────┘
```

### Layer Responsibilities

**API Layer (Routes)**
- HTTP request/response handling
- Input validation and serialization
- Error handling and status codes
- API documentation (Swagger)

**Service Layer (Business Logic)**
- Business rule enforcement
- Transaction orchestration
- Budget calculations and validations
- Cross-entity operations
- Third-party system integration (ownership and access control systems)

**Repository Layer (Data Access)**
- Database CRUD operations using psycopg2
- Parameterized SQL query execution
- Result set mapping to Python dictionaries
- Transaction management with connection context managers
- Connection pooling

## Data Models

### Entity Relationship Diagram

```mermaid
erDiagram
    TENANCY ||--o{ BUDGET : has
    TENANCY ||--o{ ALLOCATION : has
    UNIT_CONFIG ||--o{ UNIT_RESOURCE_MAPPING : contains
    BUDGET }o--|| UNIT_CONFIG : references
    ALLOCATION }o--|| UNIT_CONFIG : references
    
    TENANCY {
        int id PK
        string name UNIQUE
        int ownership_id
        int access_control_id
        jsonb metadata
        timestamp created_at
        timestamp updated_at
    }
    
    BUDGET {
        int id PK
        int tenancy_id FK
        int unit_config_id FK
        decimal balance
        timestamp created_at
        timestamp updated_at
    }
    
    BUDGET_TRANSACTION {
        int id PK
        int budget_id FK
        string transaction_type
        decimal amount
        int source_tenancy_id FK
        int destination_tenancy_id FK
        string executed_by
        timestamp executed_at
        jsonb metadata
    }
    
    ALLOCATION {
        int id PK
        int tenancy_id FK
        int unit_config_id FK
        decimal quantity
        string status
        string created_by
        timestamp created_at
        timestamp deleted_at
    }
    
    UNIT_CONFIG {
        int id PK
        string tier_name UNIQUE
        string tier_type UNIQUE
        string description
        timestamp created_at
    }
    
    UNIT_RESOURCE_MAPPING {
        int id PK
        int unit_config_id FK
        string resource_type
        decimal proportion
    }
```

### Database Schema Details

#### tenancies Table

```sql
CREATE TABLE tenancies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    ownership_id INTEGER NOT NULL,
    access_control_id INTEGER NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_tenancies_name ON tenancies(name);
CREATE INDEX idx_tenancies_ownership ON tenancies(ownership_id);
CREATE INDEX idx_tenancies_access_control ON tenancies(access_control_id);
CREATE INDEX idx_tenancies_metadata ON tenancies USING GIN(metadata);
```

**Constraints:**
- `name` must be unique and non-null
- `ownership_id` references third-party ownership system (required)
- `access_control_id` references third-party access control system (required)
- Metadata stored as JSONB for flexible querying

#### unit_configs Table

```sql
CREATE TABLE unit_configs (
    id SERIAL PRIMARY KEY,
    tier_name VARCHAR(100) NOT NULL UNIQUE,
    tier_type VARCHAR(50) NOT NULL CHECK (tier_type IN ('STORAGE', 'COMPUTE')),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_unit_configs_type ON unit_configs(tier_type);
```

**Pre-populated Data:**
- Storage Tier 1, Storage Tier 2
- Compute Tier 1, Compute Tier 2

#### unit_resource_mappings Table

```sql
CREATE TABLE unit_resource_mappings (
    id SERIAL PRIMARY KEY,
    unit_config_id INTEGER NOT NULL REFERENCES unit_configs(id) ON DELETE CASCADE,
    resource_type VARCHAR(100) NOT NULL,
    proportion DECIMAL(10, 2) NOT NULL CHECK (proportion > 0),
    UNIQUE(unit_config_id, resource_type)
);

CREATE INDEX idx_unit_mappings_config ON unit_resource_mappings(unit_config_id);
```

**Example Data:**
- Storage Tier 1: HDFS (10), S3 (1) → 10:1 ratio
- Compute Tier 1: Spark (5), Trino (3), Flink (2)

#### budgets Table

```sql
CREATE TABLE budgets (
    id SERIAL PRIMARY KEY,
    tenancy_id INTEGER NOT NULL REFERENCES tenancies(id) ON DELETE CASCADE,
    unit_config_id INTEGER NOT NULL REFERENCES unit_configs(id),
    balance DECIMAL(15, 2) NOT NULL DEFAULT 0 CHECK (balance >= 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(tenancy_id, unit_config_id)
);

CREATE INDEX idx_budgets_tenancy ON budgets(tenancy_id);
CREATE INDEX idx_budgets_unit ON budgets(unit_config_id);
```

**Constraints:**
- One budget record per tenancy per tier type
- Balance cannot be negative
- Cascade delete when tenancy is deleted

#### budget_transactions Table

```sql
CREATE TABLE budget_transactions (
    id SERIAL PRIMARY KEY,
    budget_id INTEGER NOT NULL REFERENCES budgets(id),
    transaction_type VARCHAR(50) NOT NULL CHECK (
        transaction_type IN ('ADD', 'TRANSFER_OUT', 'TRANSFER_IN', 'UNALLOCATE', 'ALLOCATE')
    ),
    amount DECIMAL(15, 2) NOT NULL,
    source_tenancy_id INTEGER REFERENCES tenancies(id),
    destination_tenancy_id INTEGER REFERENCES tenancies(id),
    executed_by VARCHAR(255) NOT NULL,
    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '{}'
);

CREATE INDEX idx_budget_txn_budget ON budget_transactions(budget_id);
CREATE INDEX idx_budget_txn_date ON budget_transactions(executed_at);
CREATE INDEX idx_budget_txn_type ON budget_transactions(transaction_type);
```

**Transaction Types:**
- ADD: Budget added to tenancy (source_tenancy_id and destination_tenancy_id are NULL)
- TRANSFER_OUT: Budget moved from this tenancy (source_tenancy_id = this tenancy, destination_tenancy_id = target tenancy)
- TRANSFER_IN: Budget moved to this tenancy (source_tenancy_id = origin tenancy, destination_tenancy_id = this tenancy)
- UNALLOCATE: Budget returned from allocation (source_tenancy_id and destination_tenancy_id are NULL)
- ALLOCATE: Budget consumed by allocation (source_tenancy_id and destination_tenancy_id are NULL)

**Field Usage:**
- `source_tenancy_id` and `destination_tenancy_id` are only populated for TRANSFER_OUT and TRANSFER_IN transactions
- For ADD, UNALLOCATE, and ALLOCATE transactions, these fields remain NULL

#### allocations Table

```sql
CREATE TABLE allocations (
    id SERIAL PRIMARY KEY,
    tenancy_id INTEGER NOT NULL REFERENCES tenancies(id) ON DELETE CASCADE,
    unit_config_id INTEGER NOT NULL REFERENCES unit_configs(id),
    quantity DECIMAL(15, 2) NOT NULL CHECK (quantity > 0),
    status VARCHAR(50) NOT NULL DEFAULT 'ACTIVE' CHECK (
        status IN ('ACTIVE', 'DELETED')
    ),
    created_by VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP
);

CREATE INDEX idx_allocations_tenancy ON allocations(tenancy_id);
CREATE INDEX idx_allocations_status ON allocations(status);
CREATE INDEX idx_allocations_unit ON allocations(unit_config_id);
```

**Soft Delete Pattern:**
- Allocations are soft-deleted (status = 'DELETED', deleted_at set)
- Maintains audit trail of all allocations

## API Design

### API Endpoints Overview

| Resource | Method | Endpoint | Description |
|----------|--------|----------|-------------|
| Tenancy | POST | /api/tenancy | Create new tenancy |
| Tenancy | GET | /api/tenancy | List all tenancies |
| Tenancy | GET | /api/tenancy/{id} | Get tenancy details |
| Tenancy | PUT | /api/tenancy/{id} | Update tenancy |
| Budget | POST | /api/budget | Add budget to tenancy |
| Budget | POST | /api/budget/transfer | Transfer budget between tenancies |
| Budget | DELETE | /api/budget/{id} | Unallocate budget |
| Budget | GET | /api/budget | List all budgets |
| Budget | GET | /api/budget/tenancy/{id} | Get budget for tenancy |
| Tier | GET | /api/tier/{tier_name}/composition | Get tier composition |
| Tier | POST | /api/tier/{tier_name}/composition | Define tier composition |
| Tier | GET | /api/tier | List all tiers |
| Allocation | POST | /api/allocation | Create allocation |
| Allocation | GET | /api/allocation | List all allocations |
| Allocation | GET | /api/allocation/tenancy/{id} | Get allocations for tenancy |
| Allocation | DELETE | /api/allocation/{id} | Delete allocation |

### Detailed API Specifications

#### 1. Tenancy APIs

**POST /api/tenancy**

*Create a new tenancy*

Request (from UI):
```json
{
  "name": "data-analytics-project",
  "owner1": "john.doe@company.com",
  "owner2": "jane.smith@company.com",
  "owner_group_number": "GRP-12345",
  "access_control_manager1": "acm1@company.com",
  "access_control_manager2": "acm2@company.com",
  "metadata": {
    "description": "Analytics platform for marketing team",
    "cost_center": "CC-9876",
    "notes": "High priority project"
  }
}
```

**Backend Processing:**
1. Receive request with owner information
2. Call third-party ownership system to get ownership_id
3. Call third-party access control system to get access_control_id
4. Store only the IDs in database (owner names are not persisted)

Response (201 Created):
```json
{
  "id": 1,
  "name": "data-analytics-project",
  "ownership_id": 12345,
  "access_control_id": 67890,
  "metadata": {
    "description": "Analytics platform for marketing team",
    "cost_center": "CC-9876",
    "notes": "High priority project"
  },
  "created_at": "2025-11-17T10:30:00Z",
  "updated_at": "2025-11-17T10:30:00Z"
}
```

**GET /api/tenancy**

*List all tenancies*

Query Parameters:
- `page` (optional): Page number (default: 1)
- `per_page` (optional): Items per page (default: 20)

Response (200 OK):
```json
{
  "tenancies": [
    {
      "id": 1,
      "name": "data-analytics-project",
      "owner1": "john.doe@company.com",
      "owner2": "jane.smith@company.com",
      "created_at": "2025-11-17T10:30:00Z"
    }
  ],
  "total": 1,
  "page": 1,
  "per_page": 20
}
```

**GET /api/tenancy/{id}**

*Get tenancy details*

Response (200 OK):
```json
{
  "id": 1,
  "name": "data-analytics-project",
  "ownership_id": 12345,
  "access_control_id": 67890,
  "metadata": {
    "description": "Analytics platform for marketing team"
  },
  "created_at": "2025-11-17T10:30:00Z",
  "updated_at": "2025-11-17T10:30:00Z"
}
```

**PUT /api/tenancy/{id}**

*Update tenancy*

Request:
```json
{
  "ownership_id": 54321,
  "metadata": {
    "description": "Updated description",
    "status": "active"
  }
}
```

Response (200 OK):
```json
{
  "id": 1,
  "name": "data-analytics-project",
  "ownership_id": 54321,
  "access_control_id": 67890,
  "metadata": {
    "description": "Updated description",
    "status": "active"
  },
  "updated_at": "2025-11-17T11:00:00Z"
}
```

#### 2. Budget APIs

**POST /api/budget**

*Add budget to a tenancy*

Request:
```json
{
  "tenancy_name": "data-analytics-project",
  "tier_name": "Storage Tier 1",
  "amount": 1000.00,
  "executed_by": "admin@company.com",
  "metadata": {
    "purchase_order": "PO-12345",
    "notes": "Q4 budget allocation"
  }
}
```

Response (201 Created):
```json
{
  "budget_id": 1,
  "tenancy_id": 1,
  "tier_name": "Storage Tier 1",
  "balance": 1000.00,
  "transaction_id": 1,
  "executed_at": "2025-11-17T10:35:00Z"
}
```

**POST /api/budget/transfer**

*Transfer budget between tenancies*

Request:
```json
{
  "source_tenancy_name": "data-analytics-project",
  "destination_tenancy_name": "ml-training-project",
  "tier_name": "Compute Tier 1",
  "amount": 250.00,
  "executed_by": "admin@company.com"
}
```

Response (200 OK):
```json
{
  "source_budget_id": 2,
  "destination_budget_id": 3,
  "amount_transferred": 250.00,
  "source_balance": 750.00,
  "destination_balance": 250.00,
  "transaction_ids": [2, 3],
  "executed_at": "2025-11-17T10:40:00Z"
}
```

**DELETE /api/budget/{budget_id}**

*Unallocate budget (remove units)*

Request Body:
```json
{
  "amount": 100.00,
  "executed_by": "admin@company.com"
}
```

Response (200 OK):
```json
{
  "budget_id": 1,
  "amount_removed": 100.00,
  "new_balance": 900.00,
  "transaction_id": 4,
  "executed_at": "2025-11-17T10:45:00Z"
}
```

**GET /api/budget/tenancy/{tenancy_id}**

*Get budget details for a tenancy*

Response (200 OK):
```json
{
  "tenancy_id": 1,
  "tenancy_name": "data-analytics-project",
  "budgets": [
    {
      "budget_id": 1,
      "tier_name": "Storage Tier 1",
      "tier_type": "STORAGE",
      "balance": 900.00,
      "created_at": "2025-11-17T10:35:00Z",
      "updated_at": "2025-11-17T10:45:00Z"
    },
    {
      "budget_id": 2,
      "tier_name": "Compute Tier 1",
      "tier_type": "COMPUTE",
      "balance": 750.00,
      "created_at": "2025-11-17T10:36:00Z",
      "updated_at": "2025-11-17T10:40:00Z"
    }
  ],
  "transactions": [
    {
      "transaction_id": 1,
      "type": "ADD",
      "amount": 1000.00,
      "tier_name": "Storage Tier 1",
      "executed_by": "admin@company.com",
      "executed_at": "2025-11-17T10:35:00Z"
    }
  ]
}
```

**GET /api/budget**

*List all budgets across all tenancies*

Response (200 OK):
```json
{
  "budgets": [
    {
      "budget_id": 1,
      "tenancy_id": 1,
      "tenancy_name": "data-analytics-project",
      "tier_name": "Storage Tier 1",
      "balance": 900.00
    }
  ],
  "total": 1
}
```

#### 3. Tier Configuration APIs

**GET /api/tier/{tier_name}/composition**

*Get tier composition details*

Response (200 OK):
```json
{
  "tier_name": "Storage Tier 1",
  "tier_type": "STORAGE",
  "description": "Standard storage tier with HDFS and S3",
  "resources": [
    {
      "resource_type": "HDFS",
      "proportion": 10.00
    },
    {
      "resource_type": "S3",
      "proportion": 1.00
    }
  ],
  "created_at": "2025-11-01T00:00:00Z"
}
```

**POST /api/tier/{tier_name}/composition**

*Define or update tier composition*

Request:
```json
{
  "tier_type": "STORAGE",
  "description": "Premium storage tier",
  "resources": [
    {
      "resource_type": "HDFS",
      "proportion": 10.00
    },
    {
      "resource_type": "S3",
      "proportion": 1.00
    }
  ]
}
```

Response (201 Created):
```json
{
  "tier_id": 1,
  "tier_name": "Storage Tier 1",
  "tier_type": "STORAGE",
  "resources": [
    {
      "resource_type": "HDFS",
      "proportion": 10.00
    },
    {
      "resource_type": "S3",
      "proportion": 1.00
    }
  ]
}
```

**GET /api/tier**

*List all tier configurations*

Response (200 OK):
```json
{
  "tiers": [
    {
      "tier_id": 1,
      "tier_name": "Storage Tier 1",
      "tier_type": "STORAGE",
      "description": "Standard storage tier"
    },
    {
      "tier_id": 2,
      "tier_name": "Compute Tier 1",
      "tier_type": "COMPUTE",
      "description": "Standard compute tier"
    }
  ]
}
```

#### 4. Allocation APIs

**POST /api/allocation**

*Create a new allocation*

Request:
```json
{
  "tenancy_name": "data-analytics-project",
  "tier_name": "Storage Tier 1",
  "quantity": 100.00,
  "created_by": "john.doe@company.com"
}
```

Response (201 Created):
```json
{
  "allocation_id": 1,
  "tenancy_id": 1,
  "tier_name": "Storage Tier 1",
  "quantity": 100.00,
  "status": "ACTIVE",
  "remaining_budget": 800.00,
  "created_at": "2025-11-17T11:00:00Z"
}
```

**GET /api/allocation**

*List all allocations*

Query Parameters:
- `status` (optional): Filter by status (ACTIVE, DELETED)
- `page`, `per_page`: Pagination

Response (200 OK):
```json
{
  "allocations": [
    {
      "allocation_id": 1,
      "tenancy_id": 1,
      "tenancy_name": "data-analytics-project",
      "tier_name": "Storage Tier 1",
      "quantity": 100.00,
      "status": "ACTIVE",
      "created_at": "2025-11-17T11:00:00Z"
    }
  ],
  "total": 1
}
```

**GET /api/allocation/tenancy/{tenancy_id}**

*Get allocations for a specific tenancy*

Response (200 OK):
```json
{
  "tenancy_id": 1,
  "tenancy_name": "data-analytics-project",
  "allocations": [
    {
      "allocation_id": 1,
      "tier_name": "Storage Tier 1",
      "tier_type": "STORAGE",
      "quantity": 100.00,
      "status": "ACTIVE",
      "created_by": "john.doe@company.com",
      "created_at": "2025-11-17T11:00:00Z"
    }
  ],
  "total_allocated": {
    "Storage Tier 1": 100.00,
    "Compute Tier 1": 50.00
  }
}
```

**DELETE /api/allocation/{allocation_id}**

*Delete an allocation (soft delete)*

Request Body:
```json
{
  "deleted_by": "john.doe@company.com"
}
```

Response (200 OK):
```json
{
  "allocation_id": 1,
  "status": "DELETED",
  "quantity_returned": 100.00,
  "new_budget_balance": 900.00,
  "deleted_at": "2025-11-17T11:30:00Z"
}
```

### Error Response Format

All error responses follow a consistent format:

```json
{
  "error": {
    "code": "INSUFFICIENT_BUDGET",
    "message": "Tenancy does not have sufficient budget for this allocation",
    "details": {
      "requested": 500.00,
      "available": 100.00,
      "tier": "Storage Tier 1"
    }
  }
}
```

**Common Error Codes:**
- `VALIDATION_ERROR` (400): Invalid input data
- `NOT_FOUND` (404): Resource not found
- `INSUFFICIENT_BUDGET` (400): Not enough budget for operation
- `DUPLICATE_RESOURCE` (409): Resource already exists
- `INTERNAL_ERROR` (500): Server error

## Components and Interfaces

### Project Structure

```
tenancy-management-api/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── db/
│   │   ├── __init__.py
│   │   ├── connection.py          # Connection pool management
│   │   └── migrations/
│   │       ├── 001_initial_schema.sql
│   │       ├── 002_add_indexes.sql
│   │       └── migration_runner.py
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── base_repository.py     # Base class with common DB operations
│   │   ├── tenancy_repository.py
│   │   ├── budget_repository.py
│   │   ├── allocation_repository.py
│   │   └── unit_repository.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── tenancy_service.py
│   │   ├── budget_service.py
│   │   ├── allocation_service.py
│   │   └── unit_service.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── tenancy_routes.py
│   │   ├── budget_routes.py
│   │   ├── allocation_routes.py
│   │   └── unit_routes.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── tenancy_schema.py
│   │   ├── budget_schema.py
│   │   ├── allocation_schema.py
│   │   └── unit_schema.py
│   └── utils/
│       ├── __init__.py
│       ├── exceptions.py
│       └── validators.py
├── tests/
│   ├── unit/
│   ├── integration/
│   └── conftest.py
├── requirements.txt
├── .env.example
└── run.py
```

### Key Components

#### 1. Database Connection Management

**Connection Pool (db/connection.py)**
```python
import psycopg2
from psycopg2 import pool
from contextlib import contextm
    id = db.Column(db.Integer, anager

class DatabasePool:
    def __init__(self, minconn=1, maxconn=10, **kwargs):
        self.pool = psycopg2.pool.ThreadedConnectionPool(
            minconn, maxconn, **kwargs
        )
    
    @contextmanager
    def get_connection(self):
        conn = self.pool.getconn()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.pool.putconn(conn)
    
    @contextmanager
    def get_cursor(self, commit=True):
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            try:
                yield cursor
                if commit:
                    conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                cursor.close()

# Global pool instance
db_pool = None

def init_db_pool(database_url):
    global db_pool
    db_pool = DatabasePool(
        minconn=2,
        maxconn=20,
        dsn=database_url
    )
```

#### 2. Base Repository Pattern

**BaseRepository (repositories/base_repository.py)**
```python
from app.db.connection import db_pool

class BaseRepository:
    def __init__(self):
        self.db_pool = db_pool
    
    def execute_query(self, query, params=None, fetch=True):
        """Execute a query and return results"""
        with self.db_pool.get_cursor() as cursor:
            cursor.execute(query, params or ())
            if fetch:
                return cursor.fetchall()
            return cursor.rowcount
    
    def execute_one(self, query, params=None):
        """Execute a query and return single result"""
        with self.db_pool.get_cursor() as cursor:
            cursor.execute(query, params or ())
            return cursor.fetchone()
    
    def execute_transaction(self, operations):
        """Execute multiple operations in a transaction"""
        with self.db_pool.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            try:
                results = []
                for query, params in operations:
                    cursor.execute(query, params)
                    if cursor.description:
                        results.append(cursor.fetchall())
                conn.commit()
                return results
            except Exception:
                conn.rollback()
                raise
            finally:
                cursor.close()
```
#### 2. Services (Business Logic)

**BudgetService Interface**
```python
class BudgetService:
    def add_budget(self, tenancy_name: str, tier_name: str, 
                   amount: Decimal, executed_by: str, metadata: dict) -> Budget
    
    def transfer_budget(self, source_tenancy: str, dest_tenancy: str,
                       tier_name: str, amount: Decimal, executed_by: str) -> tuple
    
    def unallocate_budget(self, budget_id: int, amount: Decimal, 
                         executed_by: str) -> Budget
    
    def get_tenancy_budget(self, tenancy_id: int) -> dict
    
    def get_all_budgets(self) -> list
```

**AllocationService Interface**
```python
class AllocationService:
    def create_allocation(self, tenancy_name: str, tier_name: str,
                         quantity: Decimal, created_by: str) -> Allocation
    
    def delete_allocation(self, allocation_id: int, deleted_by: str) -> Allocation
    
    def get_tenancy_allocations(self, tenancy_id: int) -> list
    
    def get_all_allocations(self, status: str = None) -> list
```

#### 3. Repositories (Data Access)

**BudgetRepository Interface**
```python
class BudgetRepository:
    def create_or_update(self, tenancy_id: int, unit_config_id: int, 
                        amount: Decimal) -> Budget
    
    def get_by_tenancy_and_tier(self, tenancy_id: int, 
                               unit_config_id: int) -> Budget
    
    def update_balance(self, budget_id: int, amount: Decimal, 
                      operation: str) -> Budget
    
    def create_transaction(self, budget_id: int, transaction_type: str,
                          amount: Decimal, **kwargs) -> BudgetTransaction
```

## External System Integration

### Third-Party System Calls

**TenancyService Integration**

When creating a tenancy, the service layer must integrate with external systems:

```python
class TenancyService:
    def create_tenancy(self, name: str, owner_info: dict, metadata: dict) -> dict:
        """
        Create tenancy with external system integration
        
        Args:
            name: Tenancy name
            owner_info: Dict containing owner1, owner2, owner_group_number,
                       access_control_manager1, access_control_manager2
            metadata: Additional metadata
        
        Returns:
            Created tenancy with ownership_id and access_control_id
        """
        # Step 1: Call ownership system to register owners and get ownership_id
        ownership_id = self._register_ownership(
            owner1=owner_info['owner1'],
            owner2=owner_info['owner2'],
            owner_group=owner_info['owner_group_number']
        )
        
        # Step 2: Call access control system to register ACL and get access_control_id
        access_control_id = self._register_access_control(
            manager1=owner_info['access_control_manager1'],
            manager2=owner_info['access_control_manager2']
        )
        
        # Step 3: Store tenancy with IDs only (not owner names)
        tenancy = self.tenancy_repository.create(
            name=name,
            ownership_id=ownership_id,
            access_control_id=access_control_id,
            metadata=metadata
        )
        
        return tenancy
    
    def _register_ownership(self, owner1: str, owner2: str, owner_group: str) -> int:
        """Call third-party ownership system - placeholder for implementation"""
        # TODO: Implement actual API call to ownership system
        pass
    
    def _register_access_control(self, manager1: str, manager2: str) -> int:
        """Call third-party access control system - placeholder for implementation"""
        # TODO: Implement actual API call to access control system
        pass
```

**Integration Notes:**
- Owner names and access control manager names are received from UI but NOT stored in database
- Backend makes synchronous calls to third-party systems during tenancy creation
- Only the returned IDs (ownership_id, access_control_id) are persisted
- Error handling should account for third-party system failures
- Consider implementing retry logic and timeouts for external calls

## Error Handling

### Exception Hierarchy

```python
class TenancyManagementException(Exception):
    """Base exception"""
    pass

class ResourceNotFoundException(TenancyManagementException):
    """Resource not found (404)"""
    pass

class ValidationException(TenancyManagementException):
    """Invalid input data (400)"""
    pass

class InsufficientBudgetException(TenancyManagementException):
    """Not enough budget (400)"""
    pass

class DuplicateResourceException(TenancyManagementException):
    """Resource already exists (409)"""
    pass

class ExternalSystemException(TenancyManagementException):
    """External system integration failure (503)"""
    pass
```

### Error Handler Registration

```python
@app.errorhandler(ResourceNotFoundException)
def handle_not_found(error):
    return jsonify({
        'error': {
            'code': 'NOT_FOUND',
            'message': str(error)
        }
    }), 404

@app.errorhandler(InsufficientBudgetException)
def handle_insufficient_budget(error):
    return jsonify({
        'error': {
            'code': 'INSUFFICIENT_BUDGET',
            'message': str(error),
            'details': error.details if hasattr(error, 'details') else {}
        }
    }), 400
```

## Testing Strategy

### Unit Tests

**Focus Areas:**
- Model validation and constraints
- Service business logic
- Repository CRUD operations
- Schema serialization/deserialization

**Example Test:**
```python
def test_budget_transfer_insufficient_funds():
    # Arrange
    source_budget = create_budget(balance=100)
    dest_budget = create_budget(balance=0)
    
    # Act & Assert
    with pytest.raises(InsufficientBudgetException):
        budget_service.transfer_budget(
            source_budget.id, dest_budget.id, amount=150
        )
```

### Integration Tests

**Focus Areas:**
- API endpoint responses
- Database transactions
- End-to-end workflows

**Example Test:**
```python
def test_allocation_creation_deducts_budget(client, db_session):
    # Create tenancy and budget
    tenancy = create_tenancy()
    budget = add_budget(tenancy, tier='Storage Tier 1', amount=1000)
    
    # Create allocation
    response = client.post('/api/allocation', json={
        'tenancy_name': tenancy.name,
        'tier_name': 'Storage Tier 1',
        'quantity': 100,
        'created_by': 'test@example.com'
    })
    
    assert response.status_code == 201
    assert budget.balance == 900
```

### Test Database

- Use PostgreSQL test database (separate from dev/prod)
- Reset database between test runs
- Use fixtures for common test data

## Security Considerations

### Authentication & Authorization

**Phase 1 (MVP):**
- No authentication (internal use only)
- Trust client-provided user identifiers

**Phase 2 (Future):**
- JWT-based authentication
- Role-based access control (RBAC)
- Tenancy-level permissions

### Input Validation

- Validate all inputs using Marshmallow schemas
- Sanitize JSONB metadata fields
- Prevent SQL injection via SQLAlchemy ORM
- Limit request payload sizes

### Database Security

- Use parameterized queries (SQLAlchemy handles this)
- Implement row-level security for multi-tenancy
- Encrypt sensitive data at rest
- Regular database backups

## Performance Considerations

### Database Optimization

**Indexing Strategy:**
- Index foreign keys (tenancy_id, unit_config_id)
- Index frequently queried fields (name, status)
- GIN index on JSONB metadata fields
- Composite indexes for common query patterns

**Query Optimization:**
- Use eager loading for relationships
- Implement pagination for list endpoints
- Add database connection pooling
- Use read replicas for reporting queries

### Caching Strategy

**Phase 1:**
- No caching (keep it simple)

**Phase 2:**
- Cache tier configurations (rarely change)
- Cache tenancy lookups by name
- Use Redis for distributed caching

### Monitoring

- Log all budget and allocation transactions
- Track API response times
- Monitor database connection pool
- Alert on failed transactions

## Deployment Considerations

### Environment Configuration

```python
# config.py
class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_SORT_KEYS = False
    
class DevelopmentConfig(Config):
    DEBUG = True
    
class ProductionConfig(Config):
    DEBUG = False
```

### Database Migrations

- Use Alembic for schema migrations
- Version control all migration scripts
- Test migrations on staging before production
- Support rollback procedures

### API Versioning

**Strategy:** URL path versioning
- `/api/v1/tenancy`
- `/api/v2/tenancy` (future)

### Health Check Endpoint

```python
@app.route('/health')
def health_check():
    try:
        db.session.execute('SELECT 1')
        return jsonify({'status': 'healthy', 'database': 'connected'}), 200
    except Exception as e:
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 503
```

## Future Enhancements

1. **Audit Logging**: Comprehensive audit trail for all operations
2. **Webhooks**: Notify external systems of budget/allocation changes
3. **Batch Operations**: Bulk budget additions and transfers
4. **Budget Forecasting**: Predict budget exhaustion based on usage patterns
5. **Multi-currency Support**: Handle different currency units
6. **Approval Workflows**: Require approval for large budget transfers
7. **GraphQL API**: Alternative to REST for complex queries
8. **Real-time Notifications**: WebSocket support for live updates
