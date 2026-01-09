"""User management endpoints.

This module provides API endpoints for creating, updating, deleting,
and retrieving organization users.
"""

import uuid

from fastapi import APIRouter, Depends

from dependencies import check_organization_exists, get_current_user_from_jwt, verify_superadmin
from services.user_service import (
    create_user_service,
    delete_user_service,
    update_user_password_service,
    get_all_users_service,
)
from models.user_models import UserRequest, Username

router = APIRouter(
    tags=["Organization User Management"],
    dependencies=[Depends(check_organization_exists)]
)


@router.post("/organizations/{organization_id}/users")
async def create_user(
    organization_id: uuid.UUID,
    user_data: UserRequest,
    _current_user: dict = Depends(verify_superadmin)
):
    """Create a new user in an organization.
    
    Args:
        organization_id: UUID of the organization.
        user_data: User creation request with username and password.
        _current_user: Authenticated superadmin user.
        
    Returns:
        Success message with user ID.
    """
    return await create_user_service(organization_id, user_data)


@router.get("/organizations/{organization_id}/users")
async def get_all_users(
    organization_id: uuid.UUID,
    _current_user: dict = Depends(verify_superadmin)
):
    """Retrieve all users in an organization.
    
    Args:
        organization_id: UUID of the organization.
        _current_user: Authenticated superadmin user.
        
    Returns:
        List of users in the organization.
    """
    return await get_all_users_service(organization_id)


@router.put("/organizations/{organization_id}/users/update_password")
async def update_user_password(
    organization_id: uuid.UUID,
    data: UserRequest,
    current_user: dict = Depends(get_current_user_from_jwt)
):
    """Update a user's password.
    
    Args:
        organization_id: UUID of the organization.
        data: User request with username and new password.
        current_user: Currently authenticated user.
        
    Returns:
        Success message.
    """
    return await update_user_password_service(organization_id, data, current_user)


@router.delete("/organizations/{organization_id}/users")
async def delete_user(
    organization_id: uuid.UUID,
    data: Username,
    current_user: dict = Depends(get_current_user_from_jwt)
):
    """Delete a user from an organization.
    
    Args:
        organization_id: UUID of the organization.
        data: Username model containing username to delete.
        current_user: Currently authenticated user.
        
    Returns:
        Success message.
    """
    return await delete_user_service(organization_id, data.username, current_user)
