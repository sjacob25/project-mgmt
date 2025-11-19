from app.repositories.budget_repository import BudgetRepository
from app.repositories.tenancy_repository import TenancyRepository
from app.utils.exceptions import ResourceNotFoundException


class BudgetService:
    
    def __init__(self):
        self.budget_repository = BudgetRepository()
        self.tenancy_repository = TenancyRepository()
    
    def add_budget(self, tenancy_id, tier_name, amount, description="Budget allocation"):
        # Validate tenancy exists
        self.tenancy_repository.get_by_id(tenancy_id)
        
        # Create or update budget
        budget = self.budget_repository.create_or_update_budget(tenancy_id, tier_name, amount)
        
        # Create transaction record
        self.budget_repository.create_transaction(
            budget['id'], 'CREDIT', amount, description
        )
        
        return budget
    
    def transfer_budget(self, from_tenancy_id, from_tier, to_tenancy_id, to_tier, amount):
        # Validate tenancies exist
        self.tenancy_repository.get_by_id(from_tenancy_id)
        self.tenancy_repository.get_by_id(to_tenancy_id)
        
        # Get source budget
        from_budget = self.budget_repository.get_by_tenancy_and_tier(from_tenancy_id, from_tier)
        if not from_budget:
            raise ResourceNotFoundException(f"Budget not found for tenancy {from_tenancy_id}, tier {from_tier}")
        
        # Deduct from source
        updated_from_budget = self.budget_repository.update_balance(from_budget['id'], -amount)
        self.budget_repository.create_transaction(
            from_budget['id'], 'DEBIT', amount, f"Transfer to tenancy {to_tenancy_id}"
        )
        
        # Add to destination
        to_budget = self.budget_repository.create_or_update_budget(to_tenancy_id, to_tier, amount)
        self.budget_repository.create_transaction(
            to_budget['id'], 'CREDIT', amount, f"Transfer from tenancy {from_tenancy_id}"
        )
        
        return {
            'from_budget': updated_from_budget,
            'to_budget': to_budget,
            'amount_transferred': amount
        }
    
    def get_tenancy_budget(self, tenancy_id):
        budgets = self.budget_repository.get_budgets_by_tenancy(tenancy_id)
        
        # Get transaction history for each budget
        for budget in budgets:
            budget['transactions'] = self.budget_repository.get_transactions_by_budget(budget['id'])
        
        return budgets
    
    def get_all_budgets(self):
        return self.budget_repository.get_all_budgets()
