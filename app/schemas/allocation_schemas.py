from flask_restx import fields, Model

# Request schemas
allocation_create_request = Model('AllocationCreateRequest', {
    'tenancy_id': fields.Integer(required=True, description='Tenancy ID'),
    'tier_name': fields.String(required=True, description='Tier name'),
    'quantity': fields.Integer(required=True, description='Quantity to allocate'),
    'metadata': fields.Raw(description='Additional metadata as JSON')
})

# Response schemas
allocation_response = Model('AllocationResponse', {
    'id': fields.Integer(description='Allocation ID'),
    'tenancy_id': fields.Integer(description='Tenancy ID'),
    'tier_name': fields.String(description='Tier name'),
    'quantity': fields.Integer(description='Allocated quantity'),
    'metadata': fields.Raw(description='Additional metadata as JSON'),
    'status': fields.String(description='Allocation status'),
    'created_at': fields.DateTime(description='Creation timestamp'),
    'updated_at': fields.DateTime(description='Last update timestamp'),
    'tenancy_name': fields.String(description='Tenancy name')
})

allocation_summary = Model('AllocationSummary', {
    'total_allocations': fields.Integer(description='Total number of allocations'),
    'total_quantity': fields.Integer(description='Total allocated quantity')
})

allocation_list_response = Model('AllocationListResponse', {
    'allocations': fields.List(fields.Nested(allocation_response)),
    'summary': fields.Nested(allocation_summary)
})
