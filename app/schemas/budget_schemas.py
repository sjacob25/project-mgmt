from flask_restx import fields, Model

# Request schemas
budget_add_request = Model('BudgetAddRequest', {
    'tenancy_id': fields.Integer(required=True, description='Tenancy ID'),
    'tier_name': fields.String(required=True, description='Tier name'),
    'amount': fields.Float(required=True, description='Budget amount'),
    'description': fields.String(description='Transaction description')
})

budget_transfer_request = Model('BudgetTransferRequest', {
    'from_tenancy_id': fields.Integer(required=True, description='Source tenancy ID'),
    'from_tier': fields.String(required=True, description='Source tier name'),
    'to_tenancy_id': fields.Integer(required=True, description='Destination tenancy ID'),
    'to_tier': fields.String(required=True, description='Destination tier name'),
    'amount': fields.Float(required=True, description='Transfer amount')
})

# Response schemas
transaction_response = Model('TransactionResponse', {
    'id': fields.Integer(description='Transaction ID'),
    'budget_id': fields.Integer(description='Budget ID'),
    'transaction_type': fields.String(description='Transaction type'),
    'amount': fields.Float(description='Transaction amount'),
    'description': fields.String(description='Transaction description'),
    'created_at': fields.DateTime(description='Transaction timestamp')
})

budget_response = Model('BudgetResponse', {
    'id': fields.Integer(description='Budget ID'),
    'tenancy_id': fields.Integer(description='Tenancy ID'),
    'tier_name': fields.String(description='Tier name'),
    'balance': fields.Float(description='Current balance'),
    'created_at': fields.DateTime(description='Creation timestamp'),
    'updated_at': fields.DateTime(description='Last update timestamp'),
    'transactions': fields.List(fields.Nested(transaction_response), description='Transaction history')
})

budget_list_response = Model('BudgetListResponse', {
    'budgets': fields.List(fields.Nested(budget_response))
})

transfer_response = Model('TransferResponse', {
    'from_budget': fields.Nested(budget_response),
    'to_budget': fields.Nested(budget_response),
    'amount_transferred': fields.Float(description='Amount transferred')
})
