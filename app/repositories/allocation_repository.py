from app.repositories.base_repository import BaseRepository
from app.utils.exceptions import ResourceNotFoundException


class AllocationRepository(BaseRepository):
    
    def create_allocation(self, tenancy_id, tier_name, quantity, metadata=None):
        query = """
        INSERT INTO allocations (tenancy_id, tier_name, quantity, metadata, status)
        VALUES (%s, %s, %s, %s, 'ACTIVE')
        RETURNING id, tenancy_id, tier_name, quantity, metadata, status, created_at, updated_at
        """
        return self.execute_one(query, (tenancy_id, tier_name, quantity, metadata))
    
    def get_by_id(self, allocation_id):
        query = """
        SELECT id, tenancy_id, tier_name, quantity, metadata, status, created_at, updated_at
        FROM allocations
        WHERE id = %s AND status != 'DELETED'
        """
        result = self.execute_one(query, (allocation_id,))
        if not result:
            raise ResourceNotFoundException(f"Allocation with id {allocation_id} not found")
        return result
    
    def get_by_tenancy(self, tenancy_id, status=None):
        if status:
            query = """
            SELECT id, tenancy_id, tier_name, quantity, metadata, status, created_at, updated_at
            FROM allocations
            WHERE tenancy_id = %s AND status = %s
            ORDER BY created_at DESC
            """
            return self.execute_query(query, (tenancy_id, status))
        else:
            query = """
            SELECT id, tenancy_id, tier_name, quantity, metadata, status, created_at, updated_at
            FROM allocations
            WHERE tenancy_id = %s AND status != 'DELETED'
            ORDER BY created_at DESC
            """
            return self.execute_query(query, (tenancy_id,))
    
    def get_all(self, status=None):
        if status:
            query = """
            SELECT a.id, a.tenancy_id, a.tier_name, a.quantity, a.metadata, a.status, 
                   a.created_at, a.updated_at, t.name as tenancy_name
            FROM allocations a
            JOIN tenancies t ON a.tenancy_id = t.id
            WHERE a.status = %s
            ORDER BY a.created_at DESC
            """
            return self.execute_query(query, (status,))
        else:
            query = """
            SELECT a.id, a.tenancy_id, a.tier_name, a.quantity, a.metadata, a.status,
                   a.created_at, a.updated_at, t.name as tenancy_name
            FROM allocations a
            JOIN tenancies t ON a.tenancy_id = t.id
            WHERE a.status != 'DELETED'
            ORDER BY a.created_at DESC
            """
            return self.execute_query(query)
    
    def soft_delete(self, allocation_id):
        query = """
        UPDATE allocations
        SET status = 'DELETED', updated_at = CURRENT_TIMESTAMP
        WHERE id = %s AND status != 'DELETED'
        RETURNING id, tenancy_id, tier_name, quantity, metadata, status, created_at, updated_at
        """
        result = self.execute_one(query, (allocation_id,))
        if not result:
            raise ResourceNotFoundException(f"Allocation with id {allocation_id} not found")
        return result
