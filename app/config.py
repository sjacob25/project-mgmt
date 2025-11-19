import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration class"""
    
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Database settings
    DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://localhost:5432/tenancy_management')
    
    # Connection pool settings
    DB_POOL_MIN_CONN = int(os.getenv('DB_POOL_MIN_CONN', '2'))
    DB_POOL_MAX_CONN = int(os.getenv('DB_POOL_MAX_CONN', '20'))
    
    # Flask-RESTX settings
    RESTX_MASK_SWAGGER = False
    RESTX_VALIDATE = True
    ERROR_404_HELP = False
    
    # API settings
    API_TITLE = 'Tenancy Management API'
    API_VERSION = '1.0'
    API_DESCRIPTION = 'REST API for managing tenancies, budgets, and resource allocations'


class DevelopmentConfig(Config):
    """Development environment configuration"""
    
    DEBUG = True
    FLASK_ENV = 'development'
    
    # More verbose logging in development
    SQLALCHEMY_ECHO = True


class ProductionConfig(Config):
    """Production environment configuration"""
    
    DEBUG = False
    FLASK_ENV = 'production'
    
    # Require secret key in production
    SECRET_KEY = os.getenv('SECRET_KEY')
    if not SECRET_KEY:
        raise ValueError("SECRET_KEY must be set in production environment")
    
    # Require database URL in production
    DATABASE_URL = os.getenv('DATABASE_URL')
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL must be set in production environment")


class TestingConfig(Config):
    """Testing environment configuration"""
    
    TESTING = True
    DEBUG = True
    
    # Use separate test database
    DATABASE_URL = os.getenv('TEST_DATABASE_URL', 'postgresql://localhost:5432/tenancy_management_test')


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(env=None):
    """
    Get configuration object based on environment
    
    Args:
        env: Environment name (development, production, testing)
             If None, uses FLASK_ENV environment variable
    
    Returns:
        Configuration class
    """
    if env is None:
        env = os.getenv('FLASK_ENV', 'development')
    
    return config.get(env, config['default'])
