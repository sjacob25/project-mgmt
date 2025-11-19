from app.repositories.unit_repository import UnitRepository


class UnitService:
    
    def __init__(self):
        self.repository = UnitRepository()
    
    def define_tier_composition(self, tier_name, description, resources):
        # Create unit config
        unit_config = self.repository.create_unit_config(tier_name, description)
        
        # Add resource mappings
        for resource_type, quantity in resources.items():
            self.repository.create_resource_mapping(
                unit_config['id'], resource_type, quantity
            )
        
        return self.get_tier_composition(tier_name)
    
    def get_tier_composition(self, tier_name):
        rows = self.repository.get_tier_composition(tier_name)
        if not rows:
            return None
        
        # Group resources by tier
        tier_info = {
            'id': rows[0]['id'],
            'tier_name': rows[0]['tier_name'],
            'description': rows[0]['description'],
            'created_at': rows[0]['created_at'],
            'resources': {}
        }
        
        for row in rows:
            if row['resource_type']:
                tier_info['resources'][row['resource_type']] = row['quantity']
        
        return tier_info
    
    def get_all_tiers(self):
        return self.repository.get_all_units()
