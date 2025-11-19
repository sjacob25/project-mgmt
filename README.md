# Tenancy Management API

A comprehensive Flask-based REST API for managing tenancies, budgets, and resource allocations in a multi-tenant environment.

## Features

- **Tenancy Management**: Create, read, update tenancies with metadata support
- **Tier Configuration**: Define resource tiers with configurable resource mappings
- **Budget Management**: Allocate, transfer, and track budgets across tenancies and tiers
- **Allocation Management**: Create and manage resource allocations with budget validation
- **Transaction Tracking**: Complete audit trail for all budget operations
- **API Documentation**: Interactive Swagger UI documentation

## Quick Start

### Prerequisites

- Python 3.8+
- PostgreSQL database
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd tenancy-model
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your database configuration
   ```

4. **Run setup script**
   ```bash
   python setup.py
   ```

5. **Start the application**
   ```bash
   python run.py
   ```

The API will be available at `http://localhost:5000` with documentation at `http://localhost:5000/api/docs`.

## API Endpoints

### Tenancy Management
- `POST /api/tenancy` - Create a new tenancy
- `GET /api/tenancy` - List all tenancies
- `GET /api/tenancy/{id}` - Get tenancy by ID
- `PUT /api/tenancy/{id}` - Update tenancy

### Tier Management
- `GET /api/tier` - List all tiers
- `GET /api/tier/{tier_name}/composition` - Get tier composition
- `POST /api/tier/{tier_name}/composition` - Define tier composition

### Budget Management
- `POST /api/budget` - Add budget to tenancy
- `GET /api/budget` - List all budgets
- `POST /api/budget/transfer` - Transfer budget between tenancies
- `GET /api/budget/tenancy/{id}` - Get budgets for a tenancy

### Allocation Management
- `POST /api/allocation` - Create new allocation
- `GET /api/allocation` - List all allocations
- `DELETE /api/allocation/{id}` - Delete allocation
- `GET /api/allocation/tenancy/{id}` - Get allocations for a tenancy

### Health Check
- `GET /health` - Service health status

## Example Usage

### Create a Tenancy
```bash
curl -X POST http://localhost:5000/api/tenancy \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-tenancy",
    "description": "My test tenancy",
    "metadata": {"environment": "development"}
  }'
```

### Add Budget
```bash
curl -X POST http://localhost:5000/api/budget \
  -H "Content-Type: application/json" \
  -d '{
    "tenancy_id": 1,
    "tier_name": "Storage Tier 1",
    "amount": 100,
    "description": "Initial budget allocation"
  }'
```

### Create Allocation
```bash
curl -X POST http://localhost:5000/api/allocation \
  -H "Content-Type: application/json" \
  -d '{
    "tenancy_id": 1,
    "tier_name": "Storage Tier 1",
    "quantity": 10,
    "metadata": {"project": "data-pipeline"}
  }'
```

## Architecture

The application follows a layered architecture:

- **API Layer**: Flask-RESTX routes with request/response validation
- **Service Layer**: Business logic and orchestration
- **Repository Layer**: Data access with connection pooling
- **Database Layer**: PostgreSQL with proper indexing and constraints

## Database Schema

The system uses the following main tables:
- `tenancies` - Tenant information
- `unit_configs` - Tier definitions
- `unit_resource_mappings` - Resource composition for tiers
- `budgets` - Budget allocations per tenancy/tier
- `budget_transactions` - Audit trail for budget operations
- `allocations` - Resource allocations

## Development

### Running Tests
```bash
python -m pytest tests/
```

### Database Migrations
Migration scripts are in `app/db/migrations/`. Run setup.py to apply all migrations.

### Adding New Features
1. Create repository methods in `app/repositories/`
2. Implement business logic in `app/services/`
3. Define schemas in `app/schemas/`
4. Create API routes in `app/api/`
5. Update `app/__init__.py` to register new routes

## Configuration

Environment variables:
- `DATABASE_URL` - PostgreSQL connection string
- `FLASK_ENV` - Environment (development/production)
- `PORT` - Server port (default: 5000)

## Error Handling

The API provides structured error responses:
- `400` - Validation errors, insufficient budget
- `404` - Resource not found
- `409` - Duplicate resource
- `500` - Internal server error
- `503` - External system error

## License

This project is licensed under the MIT License.
