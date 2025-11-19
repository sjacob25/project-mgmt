from flask import request
from flask_restx import Namespace, Resource
from app.services.allocation_service import AllocationService
from app.schemas.allocation_schemas import (
    allocation_create_request, allocation_response, allocation_list_response
)

api = Namespace('allocation', description='Allocation management operations')

# Register models
api.models[allocation_create_request.name] = allocation_create_request
api.models[allocation_response.name] = allocation_response
api.models[allocation_list_response.name] = allocation_list_response

service = AllocationService()


@api.route('')
class AllocationList(Resource):
    
    @api.marshal_with(allocation_list_response)
    def get(self):
        """Get all allocations"""
        status = request.args.get('status')
        allocations = service.get_all_allocations(status)
        return {
            'allocations': allocations,
            'summary': {
                'total_allocations': len(allocations),
                'total_quantity': sum(alloc['quantity'] for alloc in allocations)
            }
        }
    
    @api.expect(allocation_create_request)
    @api.marshal_with(allocation_response, code=201)
    def post(self):
        """Create a new allocation"""
        data = request.get_json()
        allocation = service.create_allocation(
            tenancy_id=data['tenancy_id'],
            tier_name=data['tier_name'],
            quantity=data['quantity'],
            metadata=data.get('metadata')
        )
        return allocation, 201


@api.route('/<int:allocation_id>')
class Allocation(Resource):
    
    @api.marshal_with(allocation_response)
    def delete(self, allocation_id):
        """Delete an allocation"""
        return service.delete_allocation(allocation_id)


@api.route('/tenancy/<int:tenancy_id>')
class TenancyAllocations(Resource):
    
    @api.marshal_with(allocation_list_response)
    def get(self, tenancy_id):
        """Get allocations for a tenancy"""
        status = request.args.get('status')
        return service.get_tenancy_allocations(tenancy_id, status)
