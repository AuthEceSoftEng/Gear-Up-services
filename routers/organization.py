import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException

from dependencies import (
    check_organization_exists,
    get_current_user_from_jwt,
    get_organization_id,
    verify_superadmin,
    verify_user_belongs_to_organization
)
from models.organization_models import (
    OrganizationCreateRequest,
    OrganizationResponse,
    OrganizationUpdateRequest
)
from services.organization_service import (
    create_organization_service,
    delete_organization_service,
    get_all_organizations_service,
    get_organization_info_service,
    update_organization_service
)

router = APIRouter()
TAG = "Organization Management"

# GET: Get information of the current organization


@router.get(
    "/organization/nostradamus",
    tags=[TAG],
    response_model=OrganizationResponse,
    dependencies=[Depends(verify_user_belongs_to_organization)]
)
async def get_organization_info():
    organization = check_organization_exists(get_organization_id())
    return await get_organization_info_service(organization)

# PUT: Update the current organization


@router.put("/organization/nostradamus", tags=[TAG])
async def update_organization(
    data: OrganizationUpdateRequest
):
    organization_id = get_organization_id()
    return await update_organization_service(organization_id, data)
