from flask_restx import fields, Model

# Request schemas
tier_composition_request = Model('TierCompositionRequest', {
    'description': fields.String(required=True, description='Tier description'),
    'resources': fields.Raw(required=True, description='Resource mappings as key-value pairs')
})

# Response schemas
tier_response = Model('TierResponse', {
    'id': fields.Integer(description='Tier ID'),
    'tier_name': fields.String(description='Tier name'),
    'description': fields.String(description='Tier description'),
    'created_at': fields.DateTime(description='Creation timestamp')
})

tier_composition_response = Model('TierCompositionResponse', {
    'id': fields.Integer(description='Tier ID'),
    'tier_name': fields.String(description='Tier name'),
    'description': fields.String(description='Tier description'),
    'created_at': fields.DateTime(description='Creation timestamp'),
    'resources': fields.Raw(description='Resource mappings')
})

tier_list_response = Model('TierListResponse', {
    'tiers': fields.List(fields.Nested(tier_response))
})
