from flask import Flask, jsonify
from flask_restx import Api
from app.config import get_config
from app.db.connection import init_db_pool
from app.utils.exceptions import (
    TenancyManagementException, ResourceNotFoundException, 
    ValidationException, InsufficientBudgetException,
    DuplicateResourceException, ExternalSystemException
)


def create_app(config_name=None):
    """
    Flask application factory
    
    Args:
        config_name: Configuration environment name (development, production, testing)
    
    Returns:
        Flask application instance
    """
    app = Flask(__name__)
    
    # Load configuration
    config_class = get_config(config_name)
    app.config.from_object(config_class)
    
    # Initialize database connection pool
    init_db_pool(
        database_url=app.config['DATABASE_URL'],
        minconn=app.config['DB_POOL_MIN_CONN'],
        maxconn=app.config['DB_POOL_MAX_CONN']
    )
    
    # Initialize Flask-RESTX
    api = Api(
        app,
        version='1.0',
        title='Tenancy Management API',
        description='API for managing tenancies, budgets, and allocations',
        doc='/api/docs'
    )
    
    # Register namespaces
    from app.api.tenancy_routes import api as tenancy_ns
    from app.api.budget_routes import api as budget_ns
    from app.api.allocation_routes import api as allocation_ns
    from app.api.unit_routes import api as unit_ns
    
    api.add_namespace(tenancy_ns, path='/api/tenancy')
    api.add_namespace(budget_ns, path='/api/budget')
    api.add_namespace(allocation_ns, path='/api/allocation')
    api.add_namespace(unit_ns, path='/api/tier')
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        return jsonify({'status': 'healthy', 'service': 'tenancy-management'})
    
    # Register error handlers
    register_error_handlers(app)
    
    return app


def register_error_handlers(app):
    """Register error handlers for custom exceptions"""
    
    @app.errorhandler(ResourceNotFoundException)
    def handle_not_found(error):
        return jsonify({'error': str(error)}), 404
    
    @app.errorhandler(ValidationException)
    def handle_validation_error(error):
        return jsonify({'error': str(error)}), 400
    
    @app.errorhandler(InsufficientBudgetException)
    def handle_insufficient_budget(error):
        return jsonify({'error': str(error)}), 400
    
    @app.errorhandler(DuplicateResourceException)
    def handle_duplicate_resource(error):
        return jsonify({'error': str(error)}), 409
    
    @app.errorhandler(ExternalSystemException)
    def handle_external_system_error(error):
        return jsonify({'error': str(error)}), 503
    
    @app.errorhandler(TenancyManagementException)
    def handle_tenancy_management_error(error):
        return jsonify({'error': str(error)}), 500
    
    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        return jsonify({'error': 'An unexpected error occurred'}), 500
