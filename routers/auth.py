"""Authentication endpoints.

This module provides API endpoints for user authentication and JWT token generation.
"""

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from services.auth_service import create_access_token, verify_password
from utilities.user_utils import get_user_by_username
from config import settings

router = APIRouter(tags=["Authentication"])


@router.post("/token")
async def login_for_access_token(
        form_data: OAuth2PasswordRequestForm = Depends()):
    """Authenticate user and generate JWT access token.
    
    Args:
        form_data: OAuth2 form with username and password.
        
    Returns:
        Dictionary with access_token and token_type.
        
    Raises:
        HTTPException: If credentials are invalid.
    """
    # Fetch the user by username
    user = get_user_by_username(form_data.username)

    # If user does not exist or password is incorrect
    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Use the expiration time from the settings
    access_token_expires = timedelta(minutes=settings.jwt_expiration_minutes)

    # Create the JWT access token
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )

    return {"access_token": access_token, "token_type": "bearer"}
