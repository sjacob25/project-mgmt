from flask import request
from flask_restx import Namespace, Resource
from app.services.tenancy_service import TenancyService
from app.schemas.tenancy_schemas import (
    tenancy_create_request, tenancy_update_request, 
    tenancy_response, tenancy_list_response
)

api = Namespace('tenancy', description='Tenancy management operations')

# Register models
api.models[tenancy_create_request.name] = tenancy_create_request
api.models[tenancy_update_request.name] = tenancy_update_request
api.models[tenancy_response.name] = tenancy_response
api.models[tenancy_list_response.name] = tenancy_list_response

service = TenancyService()


@api.route('')
class TenancyList(Resource):
    
    @api.marshal_with(tenancy_list_response)
    def get(self):
        """Get all tenancies"""
        limit = int(request.args.get('limit', 100))
        offset = int(request.args.get('offset', 0))
        
        tenancies = service.get_all_tenancies(limit, offset)
        return {
            'tenancies': tenancies,
            'total': len(tenancies),
            'limit': limit,
            'offset': offset
        }
    
    @api.expect(tenancy_create_request)
    @api.marshal_with(tenancy_response, code=201)
    def post(self):
        """Create a new tenancy"""
        data = request.get_json()
        tenancy = service.create_tenancy(
            name=data['name'],
            description=data['description'],
            metadata=data.get('metadata')
        )
        return tenancy, 201


@api.route('/<int:tenancy_id>')
class Tenancy(Resource):
    
    @api.marshal_with(tenancy_response)
    def get(self, tenancy_id):
        """Get tenancy by ID"""
        return service.get_tenancy_by_id(tenancy_id)
    
    @api.expect(tenancy_update_request)
    @api.marshal_with(tenancy_response)
    def put(self, tenancy_id):
        """Update tenancy"""
        data = request.get_json()
        return service.update_tenancy(
            tenancy_id=tenancy_id,
            name=data.get('name'),
            description=data.get('description'),
            metadata=data.get('metadata')
        )
