-- Add indexes for performance optimization

-- Tenancies indexes
CREATE INDEX IF NOT EXISTS idx_tenancies_name ON tenancies(name);
CREATE INDEX IF NOT EXISTS idx_tenancies_ownership ON tenancies(ownership_id);
CREATE INDEX IF NOT EXISTS idx_tenancies_access_control ON tenancies(access_control_id);
CREATE INDEX IF NOT EXISTS idx_tenancies_metadata ON tenancies USING GIN(metadata);

-- Unit configs indexes
CREATE INDEX IF NOT EXISTS idx_unit_configs_type ON unit_configs(tier_type);

-- Unit resource mappings indexes
CREATE INDEX IF NOT EXISTS idx_unit_mappings_config ON unit_resource_mappings(unit_config_id);

-- Budgets indexes
CREATE INDEX IF NOT EXISTS idx_budgets_tenancy ON budgets(tenancy_id);
CREATE INDEX IF NOT EXISTS idx_budgets_unit ON budgets(unit_config_id);

-- Budget transactions indexes
CREATE INDEX IF NOT EXISTS idx_budget_txn_budget ON budget_transactions(budget_id);
CREATE INDEX IF NOT EXISTS idx_budget_txn_date ON budget_transactions(executed_at);
CREATE INDEX IF NOT EXISTS idx_budget_txn_type ON budget_transactions(transaction_type);

-- Allocations indexes
CREATE INDEX IF NOT EXISTS idx_allocations_tenancy ON allocations(tenancy_id);
CREATE INDEX IF NOT EXISTS idx_allocations_status ON allocations(status);
CREATE INDEX IF NOT EXISTS idx_allocations_unit ON allocations(unit_config_id);
