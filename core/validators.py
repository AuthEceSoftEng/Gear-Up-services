"""Validation utilities for input sanitization and enforcement.

Provides reusable validators for CQL identifiers, password strength,
and special character detection.
"""

import re

from core.exceptions import ValidationError


def validate_cql_identifier(name: str, label: str = "identifier") -> str:
    """Validate that a string is a safe CQL identifier.

    CQL identifiers must start with a letter or underscore, followed by
    letters, digits, or underscores.

    Args:
        name: The identifier string to validate.
        label: A human-readable label for error messages (e.g. "table name").

    Returns:
        The validated identifier string.

    Raises:
        ValidationError: If the identifier is invalid.
    """
    if not name or not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", name):
        raise ValidationError(detail=f"Invalid {label}: '{name}'")
    return name


def validate_password_strength(password: str) -> str:
    """Validate that a password meets minimum strength requirements.

    Requirements:
        - At least 8 characters long
        - Contains at least one uppercase letter
        - Contains at least one lowercase letter
        - Contains at least one digit
        - Contains at least one special character

    Args:
        password: The password string to validate.

    Returns:
        The validated password string.

    Raises:
        ValidationError: If the password does not meet requirements.
    """
    if len(password) < 8:
        raise ValidationError(detail="Password must be at least 8 characters long")
    if not re.search(r"[A-Z]", password):
        raise ValidationError(detail="Password must contain at least one uppercase letter")
    if not re.search(r"[a-z]", password):
        raise ValidationError(detail="Password must contain at least one lowercase letter")
    if not re.search(r"\d", password):
        raise ValidationError(detail="Password must contain at least one digit")
    if not re.search(r"[!@#%^&*(),.?\":{}|<>\-_=+\[\]~/\\`;']", password):
        raise ValidationError(detail="Password must contain at least one special character")
    return password


def contains_special_characters(
    s: str,
    allow_spaces: bool = False,
    allow_underscores: bool = False,
    allow_special_chars: bool = False,
) -> bool:
    """Check if a string contains special characters.

    The ``$`` character is always rejected regardless of flags.

    Args:
        s: The string to check.
        allow_spaces: If True, spaces are not considered special.
        allow_underscores: If True, underscores are not considered special.
        allow_special_chars: If True, most special characters are allowed
            (except ``$``).

    Returns:
        True if the string contains disallowed special characters.
    """
    if "$" in s:
        return True

    if allow_special_chars:
        return False

    pattern = r"[a-zA-Z0-9]"
    if allow_spaces:
        pattern = r"[a-zA-Z0-9 ]"
    if allow_underscores:
        pattern = pattern[:-1] + r"_]"
    if allow_spaces and allow_underscores:
        pattern = r"[a-zA-Z0-9 _]"

    cleaned = re.sub(pattern, "", s)
    return len(cleaned) > 0
