"""
Custom exception classes for the Tenancy Management System.
"""


class TenancyManagementException(Exception):
    """
    Base exception class for all Tenancy Management System exceptions.
    All custom exceptions should inherit from this class.
    """
    
    def __init__(self, message, details=None):
        """
        Initialize the exception.
        
        Args:
            message (str): Human-readable error message
            details (dict): Optional additional error details
        """
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ResourceNotFoundException(TenancyManagementException):
    """
    Exception raised when a requested resource is not found.
    HTTP Status Code: 404
    
    Examples:
        - Tenancy not found
        - Budget not found
        - Allocation not found
        - Tier configuration not found
    """
    pass


class ValidationException(TenancyManagementException):
    """
    Exception raised when input validation fails.
    HTTP Status Code: 400
    
    Examples:
        - Missing required fields
        - Invalid data types
        - Invalid field values
        - Invalid JSONB metadata format
    """
    pass


class InsufficientBudgetException(TenancyManagementException):
    """
    Exception raised when a tenancy does not have sufficient budget
    for an allocation or transfer operation.
    HTTP Status Code: 400
    
    Examples:
        - Attempting to allocate more units than available
        - Attempting to transfer more budget than available
        - Attempting to unallocate more budget than exists
    """
    
    def __init__(self, message, requested=None, available=None, tier=None):
        """
        Initialize the exception with budget details.
        
        Args:
            message (str): Human-readable error message
            requested (Decimal): Amount requested
            available (Decimal): Amount available
            tier (str): Tier name
        """
        details = {}
        if requested is not None:
            details['requested'] = float(requested)
        if available is not None:
            details['available'] = float(available)
        if tier is not None:
            details['tier'] = tier
        
        super().__init__(message, details)


class DuplicateResourceException(TenancyManagementException):
    """
    Exception raised when attempting to create a resource that already exists.
    HTTP Status Code: 409
    
    Examples:
        - Creating a tenancy with a name that already exists
        - Creating a tier configuration that already exists
    """
    pass


class ExternalSystemException(TenancyManagementException):
    """
    Exception raised when an external system integration fails.
    HTTP Status Code: 503
    
    Examples:
        - Ownership system API call failure
        - Access control system API call failure
        - Third-party service timeout
    """
    
    def __init__(self, message, system_name=None, original_error=None):
        """
        Initialize the exception with external system details.
        
        Args:
            message (str): Human-readable error message
            system_name (str): Name of the external system
            original_error (Exception): Original exception from external system
        """
        details = {}
        if system_name:
            details['system'] = system_name
        if original_error:
            details['original_error'] = str(original_error)
        
        super().__init__(message, details)
