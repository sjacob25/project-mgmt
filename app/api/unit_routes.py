from flask import request
from flask_restx import Namespace, Resource
from app.services.unit_service import UnitService
from app.schemas.unit_schemas import (
    tier_composition_request, tier_response, 
    tier_composition_response, tier_list_response
)

api = Namespace('tier', description='Tier management operations')

# Register models
api.models[tier_composition_request.name] = tier_composition_request
api.models[tier_response.name] = tier_response
api.models[tier_composition_response.name] = tier_composition_response
api.models[tier_list_response.name] = tier_list_response

service = UnitService()


@api.route('')
class TierList(Resource):
    
    @api.marshal_with(tier_list_response)
    def get(self):
        """Get all tiers"""
        tiers = service.get_all_tiers()
        return {'tiers': tiers}


@api.route('/<string:tier_name>/composition')
class TierComposition(Resource):
    
    @api.marshal_with(tier_composition_response)
    def get(self, tier_name):
        """Get tier composition"""
        return service.get_tier_composition(tier_name)
    
    @api.expect(tier_composition_request)
    @api.marshal_with(tier_composition_response, code=201)
    def post(self, tier_name):
        """Define tier composition"""
        data = request.get_json()
        composition = service.define_tier_composition(
            tier_name=tier_name,
            description=data['description'],
            resources=data['resources']
        )
        return composition, 201
