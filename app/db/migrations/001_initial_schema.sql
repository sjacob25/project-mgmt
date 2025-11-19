-- Initial schema for Tenancy Management System
-- Creates all core tables: tenancies, unit_configs, unit_resource_mappings, budgets, budget_transactions, allocations

-- Tenancies table
CREATE TABLE IF NOT EXISTS tenancies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    ownership_id INTEGER NOT NULL,
    access_control_id INTEGER NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Unit configurations table (tier definitions)
CREATE TABLE IF NOT EXISTS unit_configs (
    id SERIAL PRIMARY KEY,
    tier_name VARCHAR(100) NOT NULL UNIQUE,
    tier_type VARCHAR(50) NOT NULL CHECK (tier_type IN ('STORAGE', 'COMPUTE')),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Unit resource mappings table (tier composition)
CREATE TABLE IF NOT EXISTS unit_resource_mappings (
    id SERIAL PRIMARY KEY,
    unit_config_id INTEGER NOT NULL REFERENCES unit_configs(id) ON DELETE CASCADE,
    resource_type VARCHAR(100) NOT NULL,
    proportion DECIMAL(10, 2) NOT NULL CHECK (proportion > 0),
    UNIQUE(unit_config_id, resource_type)
);

-- Budgets table
CREATE TABLE IF NOT EXISTS budgets (
    id SERIAL PRIMARY KEY,
    tenancy_id INTEGER NOT NULL REFERENCES tenancies(id) ON DELETE CASCADE,
    unit_config_id INTEGER NOT NULL REFERENCES unit_configs(id),
    balance DECIMAL(15, 2) NOT NULL DEFAULT 0 CHECK (balance >= 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(tenancy_id, unit_config_id)
);

-- Budget transactions table (audit trail)
CREATE TABLE IF NOT EXISTS budget_transactions (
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

-- Allocations table
CREATE TABLE IF NOT EXISTS allocations (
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
