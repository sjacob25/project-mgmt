from app.repositories.tenancy_repository import TenancyRepository
from app.utils.validators import validate_tenancy_name, validate_metadata


class TenancyService:
    
    def __init__(self):
        self.repository = TenancyRepository()
    
    def create_tenancy(self, name, description, metadata=None):
        validate_tenancy_name(name)
        if metadata:
            validate_metadata(metadata)
        
        tenancy = self.repository.create(name, description, metadata)
        
        # Placeholder for external system integration
        self._register_ownership(tenancy['id'], name)
        self._register_access_control(tenancy['id'], name)
        
        return tenancy
    
    def get_tenancy_by_id(self, tenancy_id):
        return self.repository.get_by_id(tenancy_id)
    
    def get_all_tenancies(self, limit=100, offset=0):
        return self.repository.get_all(limit, offset)
    
    def update_tenancy(self, tenancy_id, name=None, description=None, metadata=None):
        if name:
            validate_tenancy_name(name)
        if metadata:
            validate_metadata(metadata)
        
        return self.repository.update(tenancy_id, name, description, metadata)
    
    def _register_ownership(self, tenancy_id, name):
        # Placeholder for external ownership system integration
        pass
    
    def _register_access_control(self, tenancy_id, name):
        # Placeholder for external access control system integration
        pass
