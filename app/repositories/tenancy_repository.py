from app.repositories.base_repository import BaseRepository
from app.utils.exceptions import ResourceNotFoundException, DuplicateResourceException


class TenancyRepository(BaseRepository):
    
    def create(self, name, description, metadata=None):
        query = """
        INSERT INTO tenancies (name, description, metadata)
        VALUES (%s, %s, %s)
        RETURNING id, name, description, metadata, created_at, updated_at
        """
        try:
            return self.execute_one(query, (name, description, metadata))
        except Exception as e:
            if "duplicate key" in str(e).lower():
                raise DuplicateResourceException(f"Tenancy with name '{name}' already exists")
            raise
    
    def get_by_id(self, tenancy_id):
        query = """
        SELECT id, name, description, metadata, created_at, updated_at
        FROM tenancies
        WHERE id = %s
        """
        result = self.execute_one(query, (tenancy_id,))
        if not result:
            raise ResourceNotFoundException(f"Tenancy with id {tenancy_id} not found")
        return result
    
    def get_by_name(self, name):
        query = """
        SELECT id, name, description, metadata, created_at, updated_at
        FROM tenancies
        WHERE name = %s
        """
        return self.execute_one(query, (name,))
    
    def get_all(self, limit=100, offset=0):
        query = """
        SELECT id, name, description, metadata, created_at, updated_at
        FROM tenancies
        ORDER BY created_at DESC
        LIMIT %s OFFSET %s
        """
        return self.execute_query(query, (limit, offset))
    
    def update(self, tenancy_id, name=None, description=None, metadata=None):
        updates = []
        params = []
        
        if name is not None:
            updates.append("name = %s")
            params.append(name)
        if description is not None:
            updates.append("description = %s")
            params.append(description)
        if metadata is not None:
            updates.append("metadata = %s")
            params.append(metadata)
        
        if not updates:
            return self.get_by_id(tenancy_id)
        
        updates.append("updated_at = CURRENT_TIMESTAMP")
        params.append(tenancy_id)
        
        query = f"""
        UPDATE tenancies
        SET {', '.join(updates)}
        WHERE id = %s
        RETURNING id, name, description, metadata, created_at, updated_at
        """
        
        result = self.execute_one(query, params)
        if not result:
            raise ResourceNotFoundException(f"Tenancy with id {tenancy_id} not found")
        return result
