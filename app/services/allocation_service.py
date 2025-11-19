from app.repositories.allocation_repository import AllocationRepository
from app.repositories.budget_repository import BudgetRepository
from app.repositories.tenancy_repository import TenancyRepository
from app.utils.exceptions import InsufficientBudgetException, ResourceNotFoundException


class AllocationService:
    
    def __init__(self):
        self.allocation_repository = AllocationRepository()
        self.budget_repository = BudgetRepository()
        self.tenancy_repository = TenancyRepository()
    
    def create_allocation(self, tenancy_id, tier_name, quantity, metadata=None):
        # Validate tenancy exists
        self.tenancy_repository.get_by_id(tenancy_id)
        
        # Check budget availability
        budget = self.budget_repository.get_by_tenancy_and_tier(tenancy_id, tier_name)
        if not budget or budget['balance'] < quantity:
            raise InsufficientBudgetException(f"Insufficient budget for {quantity} units of {tier_name}")
        
        # Deduct from budget
        self.budget_repository.update_balance(budget['id'], -quantity)
        self.budget_repository.create_transaction(
            budget['id'], 'DEBIT', quantity, f"Allocation creation - {quantity} units"
        )
        
        # Create allocation
        allocation = self.allocation_repository.create_allocation(
            tenancy_id, tier_name, quantity, metadata
        )
        
        return allocation
    
    def delete_allocation(self, allocation_id):
        # Get allocation details
        allocation = self.allocation_repository.get_by_id(allocation_id)
        
        # Return budget
        budget = self.budget_repository.get_by_tenancy_and_tier(
            allocation['tenancy_id'], allocation['tier_name']
        )
        if budget:
            self.budget_repository.update_balance(budget['id'], allocation['quantity'])
            self.budget_repository.create_transaction(
                budget['id'], 'CREDIT', allocation['quantity'], 
                f"Allocation deletion - returned {allocation['quantity']} units"
            )
        
        # Soft delete allocation
        return self.allocation_repository.soft_delete(allocation_id)
    
    def get_tenancy_allocations(self, tenancy_id, status=None):
        allocations = self.allocation_repository.get_by_tenancy(tenancy_id, status)
        
        # Calculate aggregations
        total_allocations = len(allocations)
        total_quantity = sum(alloc['quantity'] for alloc in allocations)
        
        return {
            'allocations': allocations,
            'summary': {
                'total_allocations': total_allocations,
                'total_quantity': total_quantity
            }
        }
    
    def get_all_allocations(self, status=None):
        return self.allocation_repository.get_all(status)
