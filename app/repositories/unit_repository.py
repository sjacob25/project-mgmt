from app.repositories.base_repository import BaseRepository
from app.utils.exceptions import ResourceNotFoundException, DuplicateResourceException


class UnitRepository(BaseRepository):
    
    def create_unit_config(self, tier_name, description):
        query = """
        INSERT INTO unit_configs (tier_name, description)
        VALUES (%s, %s)
        RETURNING id, tier_name, description, created_at
        """
        try:
            return self.execute_one(query, (tier_name, description))
        except Exception as e:
            if "duplicate key" in str(e).lower():
                raise DuplicateResourceException(f"Tier '{tier_name}' already exists")
            raise
    
    def get_by_tier_name(self, tier_name):
        query = """
        SELECT id, tier_name, description, created_at
        FROM unit_configs
        WHERE tier_name = %s
        """
        result = self.execute_one(query, (tier_name,))
        if not result:
            raise ResourceNotFoundException(f"Tier '{tier_name}' not found")
        return result
    
    def get_all_units(self):
        query = """
        SELECT id, tier_name, description, created_at
        FROM unit_configs
        ORDER BY tier_name
        """
        return self.execute_query(query)
    
    def create_resource_mapping(self, unit_config_id, resource_type, quantity):
        query = """
        INSERT INTO unit_resource_mappings (unit_config_id, resource_type, quantity)
        VALUES (%s, %s, %s)
        RETURNING id, unit_config_id, resource_type, quantity
        """
        return self.execute_one(query, (unit_config_id, resource_type, quantity))
    
    def get_resource_mappings(self, unit_config_id):
        query = """
        SELECT id, unit_config_id, resource_type, quantity
        FROM unit_resource_mappings
        WHERE unit_config_id = %s
        """
        return self.execute_query(query, (unit_config_id,))
    
    def get_tier_composition(self, tier_name):
        query = """
        SELECT uc.id, uc.tier_name, uc.description, uc.created_at,
               urm.resource_type, urm.quantity
        FROM unit_configs uc
        LEFT JOIN unit_resource_mappings urm ON uc.id = urm.unit_config_id
        WHERE uc.tier_name = %s
        """
        return self.execute_query(query, (tier_name,))
