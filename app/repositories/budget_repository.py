from app.repositories.base_repository import BaseRepository
from app.utils.exceptions import ResourceNotFoundException, InsufficientBudgetException


class BudgetRepository(BaseRepository):
    
    def create_or_update_budget(self, tenancy_id, tier_name, amount):
        query = """
        INSERT INTO budgets (tenancy_id, tier_name, balance)
        VALUES (%s, %s, %s)
        ON CONFLICT (tenancy_id, tier_name)
        DO UPDATE SET balance = budgets.balance + EXCLUDED.balance, updated_at = CURRENT_TIMESTAMP
        RETURNING id, tenancy_id, tier_name, balance, created_at, updated_at
        """
        return self.execute_one(query, (tenancy_id, tier_name, amount))
    
    def get_by_tenancy_and_tier(self, tenancy_id, tier_name):
        query = """
        SELECT id, tenancy_id, tier_name, balance, created_at, updated_at
        FROM budgets
        WHERE tenancy_id = %s AND tier_name = %s
        """
        return self.execute_one(query, (tenancy_id, tier_name))
    
    def update_balance(self, budget_id, amount):
        query = """
        UPDATE budgets
        SET balance = balance + %s, updated_at = CURRENT_TIMESTAMP
        WHERE id = %s AND balance + %s >= 0
        RETURNING id, tenancy_id, tier_name, balance, created_at, updated_at
        """
        result = self.execute_one(query, (amount, budget_id, amount))
        if not result:
            raise InsufficientBudgetException("Insufficient budget for this operation")
        return result
    
    def create_transaction(self, budget_id, transaction_type, amount, description):
        query = """
        INSERT INTO budget_transactions (budget_id, transaction_type, amount, description)
        VALUES (%s, %s, %s, %s)
        RETURNING id, budget_id, transaction_type, amount, description, created_at
        """
        return self.execute_one(query, (budget_id, transaction_type, amount, description))
    
    def get_transactions_by_budget(self, budget_id):
        query = """
        SELECT id, budget_id, transaction_type, amount, description, created_at
        FROM budget_transactions
        WHERE budget_id = %s
        ORDER BY created_at DESC
        """
        return self.execute_query(query, (budget_id,))
    
    def get_budgets_by_tenancy(self, tenancy_id):
        query = """
        SELECT id, tenancy_id, tier_name, balance, created_at, updated_at
        FROM budgets
        WHERE tenancy_id = %s
        """
        return self.execute_query(query, (tenancy_id,))
    
    def get_all_budgets(self):
        query = """
        SELECT b.id, b.tenancy_id, b.tier_name, b.balance, b.created_at, b.updated_at,
               t.name as tenancy_name
        FROM budgets b
        JOIN tenancies t ON b.tenancy_id = t.id
        ORDER BY b.created_at DESC
        """
        return self.execute_query(query)
