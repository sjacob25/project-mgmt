"""
Validation utility functions for the Tenancy Management System.
"""
import json
from decimal import Decimal, InvalidOperation
from app.utils.exceptions import ValidationException


def validate_tenancy_name(name):
    """
    Validate tenancy name.
    
    Args:
        name (str): Tenancy name to validate
    
    Raises:
        ValidationException: If name is invalid
    
    Returns:
        str: Validated name
    """
    if not name:
        raise ValidationException("Tenancy name is required")
    
    if not isinstance(name, str):
        raise ValidationException("Tenancy name must be a string")
    
    name = name.strip()
    
    if len(name) == 0:
        raise ValidationException("Tenancy name cannot be empty")
    
    if len(name) > 255:
        raise ValidationException("Tenancy name cannot exceed 255 characters")
    
    return name


def validate_ownership_id(ownership_id):
    """
    Validate ownership ID.
    
    Args:
        ownership_id (int): Ownership ID to validate
    
    Raises:
        ValidationException: If ownership_id is invalid
    
    Returns:
        int: Validated ownership ID
    """
    if ownership_id is None:
        raise ValidationException("Ownership ID is required")
    
    if not isinstance(ownership_id, int):
        raise ValidationException("Ownership ID must be an integer")
    
    if ownership_id <= 0:
        raise ValidationException("Ownership ID must be a positive integer")
    
    return ownership_id


def validate_access_control_id(access_control_id):
    """
    Validate access control ID.
    
    Args:
        access_control_id (int): Access control ID to validate
    
    Raises:
        ValidationException: If access_control_id is invalid
    
    Returns:
        int: Validated access control ID
    """
    if access_control_id is None:
        raise ValidationException("Access control ID is required")
    
    if not isinstance(access_control_id, int):
        raise ValidationException("Access control ID must be an integer")
    
    if access_control_id <= 0:
        raise ValidationException("Access control ID must be a positive integer")
    
    return access_control_id


def validate_budget_amount(amount, field_name="amount"):
    """
    Validate budget amount or quantity.
    
    Args:
        amount: Amount to validate (can be int, float, Decimal, or string)
        field_name (str): Name of the field for error messages
    
    Raises:
        ValidationException: If amount is invalid
    
    Returns:
        Decimal: Validated amount as Decimal
    """
    if amount is None:
        raise ValidationException(f"{field_name} is required")
    
    # Convert to Decimal
    try:
        if isinstance(amount, str):
            amount = Decimal(amount)
        elif isinstance(amount, (int, float)):
            amount = Decimal(str(amount))
        elif not isinstance(amount, Decimal):
            raise ValidationException(f"{field_name} must be a number")
    except (InvalidOperation, ValueError):
        raise ValidationException(f"{field_name} must be a valid number")
    
    # Validate positive
    if amount <= 0:
        raise ValidationException(f"{field_name} must be greater than zero")
    
    # Validate precision (max 2 decimal places)
    if amount.as_tuple().exponent < -2:
        raise ValidationException(f"{field_name} cannot have more than 2 decimal places")
    
    return amount


def validate_quantity(quantity):
    """
    Validate allocation quantity.
    
    Args:
        quantity: Quantity to validate
    
    Raises:
        ValidationException: If quantity is invalid
    
    Returns:
        Decimal: Validated quantity as Decimal
    """
    return validate_budget_amount(quantity, field_name="quantity")


def validate_metadata(metadata):
    """
    Validate JSONB metadata field.
    
    Args:
        metadata: Metadata to validate (dict or JSON string)
    
    Raises:
        ValidationException: If metadata is invalid
    
    Returns:
        dict: Validated metadata as dictionary
    """
    if metadata is None:
        return {}
    
    # If it's a string, try to parse as JSON
    if isinstance(metadata, str):
        try:
            metadata = json.loads(metadata)
        except json.JSONDecodeError as e:
            raise ValidationException(f"Invalid JSON metadata: {str(e)}")
    
    # Must be a dictionary
    if not isinstance(metadata, dict):
        raise ValidationException("Metadata must be a JSON object (dictionary)")
    
    # Validate that all keys are strings
    for key in metadata.keys():
        if not isinstance(key, str):
            raise ValidationException("All metadata keys must be strings")
    
    # Validate that values are JSON-serializable
    try:
        json.dumps(metadata)
    except (TypeError, ValueError) as e:
        raise ValidationException(f"Metadata contains non-serializable values: {str(e)}")
    
    return metadata


def validate_tier_name(tier_name):
    """
    Validate tier name.
    
    Args:
        tier_name (str): Tier name to validate
    
    Raises:
        ValidationException: If tier_name is invalid
    
    Returns:
        str: Validated tier name
    """
    if not tier_name:
        raise ValidationException("Tier name is required")
    
    if not isinstance(tier_name, str):
        raise ValidationException("Tier name must be a string")
    
    tier_name = tier_name.strip()
    
    if len(tier_name) == 0:
        raise ValidationException("Tier name cannot be empty")
    
    if len(tier_name) > 100:
        raise ValidationException("Tier name cannot exceed 100 characters")
    
    return tier_name


def validate_tier_type(tier_type):
    """
    Validate tier type.
    
    Args:
        tier_type (str): Tier type to validate
    
    Raises:
        ValidationException: If tier_type is invalid
    
    Returns:
        str: Validated tier type
    """
    if not tier_type:
        raise ValidationException("Tier type is required")
    
    if not isinstance(tier_type, str):
        raise ValidationException("Tier type must be a string")
    
    tier_type = tier_type.strip().upper()
    
    valid_types = ['STORAGE', 'COMPUTE']
    if tier_type not in valid_types:
        raise ValidationException(
            f"Tier type must be one of: {', '.join(valid_types)}"
        )
    
    return tier_type


def validate_proportion(proportion):
    """
    Validate resource proportion in tier composition.
    
    Args:
        proportion: Proportion to validate
    
    Raises:
        ValidationException: If proportion is invalid
    
    Returns:
        Decimal: Validated proportion as Decimal
    """
    return validate_budget_amount(proportion, field_name="proportion")


def validate_required_fields(data, required_fields):
    """
    Validate that all required fields are present in data.
    
    Args:
        data (dict): Data dictionary to validate
        required_fields (list): List of required field names
    
    Raises:
        ValidationException: If any required field is missing
    """
    if not isinstance(data, dict):
        raise ValidationException("Data must be a dictionary")
    
    missing_fields = [field for field in required_fields if field not in data]
    
    if missing_fields:
        raise ValidationException(
            f"Missing required fields: {', '.join(missing_fields)}"
        )
