from flask_restx import fields, Model

# Request schemas
tenancy_create_request = Model('TenancyCreateRequest', {
    'name': fields.String(required=True, description='Tenancy name'),
    'description': fields.String(required=True, description='Tenancy description'),
    'metadata': fields.Raw(description='Additional metadata as JSON')
})

tenancy_update_request = Model('TenancyUpdateRequest', {
    'name': fields.String(description='Tenancy name'),
    'description': fields.String(description='Tenancy description'),
    'metadata': fields.Raw(description='Additional metadata as JSON')
})

# Response schemas
tenancy_response = Model('TenancyResponse', {
    'id': fields.Integer(description='Tenancy ID'),
    'name': fields.String(description='Tenancy name'),
    'description': fields.String(description='Tenancy description'),
    'metadata': fields.Raw(description='Additional metadata as JSON'),
    'created_at': fields.DateTime(description='Creation timestamp'),
    'updated_at': fields.DateTime(description='Last update timestamp')
})

tenancy_list_response = Model('TenancyListResponse', {
    'tenancies': fields.List(fields.Nested(tenancy_response)),
    'total': fields.Integer(description='Total number of tenancies'),
    'limit': fields.Integer(description='Results limit'),
    'offset': fields.Integer(description='Results offset')
})
