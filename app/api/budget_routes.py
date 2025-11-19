from flask import request
from flask_restx import Namespace, Resource
from app.services.budget_service import BudgetService
from app.schemas.budget_schemas import (
    budget_add_request, budget_transfer_request,
    budget_response, budget_list_response, transfer_response
)

api = Namespace('budget', description='Budget management operations')

# Register models
api.models[budget_add_request.name] = budget_add_request
api.models[budget_transfer_request.name] = budget_transfer_request
api.models[budget_response.name] = budget_response
api.models[budget_list_response.name] = budget_list_response
api.models[transfer_response.name] = transfer_response

service = BudgetService()


@api.route('')
class BudgetList(Resource):
    
    @api.marshal_with(budget_list_response)
    def get(self):
        """Get all budgets"""
        budgets = service.get_all_budgets()
        return {'budgets': budgets}
    
    @api.expect(budget_add_request)
    @api.marshal_with(budget_response, code=201)
    def post(self):
        """Add budget to tenancy"""
        data = request.get_json()
        budget = service.add_budget(
            tenancy_id=data['tenancy_id'],
            tier_name=data['tier_name'],
            amount=data['amount'],
            description=data.get('description', 'Budget allocation')
        )
        return budget, 201


@api.route('/transfer')
class BudgetTransfer(Resource):
    
    @api.expect(budget_transfer_request)
    @api.marshal_with(transfer_response)
    def post(self):
        """Transfer budget between tenancies"""
        data = request.get_json()
        result = service.transfer_budget(
            from_tenancy_id=data['from_tenancy_id'],
            from_tier=data['from_tier'],
            to_tenancy_id=data['to_tenancy_id'],
            to_tier=data['to_tier'],
            amount=data['amount']
        )
        return result


@api.route('/tenancy/<int:tenancy_id>')
class TenancyBudget(Resource):
    
    @api.marshal_with(budget_list_response)
    def get(self, tenancy_id):
        """Get budgets for a tenancy"""
        budgets = service.get_tenancy_budget(tenancy_id)
        return {'budgets': budgets}
