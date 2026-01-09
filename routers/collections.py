import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query

from dependencies import (
    check_organization_exists,
    check_project_exists,
    get_organization_id,
    verify_api_key_access,
    verify_endpoint_access,
    verify_master_access
)
from models.collection_models import (
    CollectionCreateRequest,
    CollectionResponse,
    CollectionUpdateRequest
)
from services.collection_service import (
    create_collection_service,
    delete_collection_service,
    get_all_collections_service,
    get_collection_info_service,
    update_collection_service
)
from utilities.collection_utils import check_collection_exists

router = APIRouter(dependencies=[Depends(check_project_exists)])
TAG = "Collection Management"

# Create a new collection


@router.post(
    "/projects/{project_id}/collections",
    tags=[TAG],
    dependencies=[Depends(verify_master_access)]
)
async def create_collection(
    project_id: uuid.UUID,
    collection_data: CollectionCreateRequest,
):
    organization_id = get_organization_id()
    return await create_collection_service(organization_id, project_id, collection_data)

# Update an existing collection


@router.put("/projects/{project_id}/collections/{collection_id}",
            tags=[TAG],
            dependencies=[Depends(check_collection_exists),
                          Depends(verify_master_access)])
async def update_collection(
    project_id: uuid.UUID,
    collection_id: uuid.UUID,
    collection_data: CollectionUpdateRequest
):
    organization_id = get_organization_id()
    return await update_collection_service(organization_id, project_id, collection_id, collection_data)

# Delete a collection


@router.delete(
    "/projects/{project_id}/collections/{collection_id}",
    tags=[TAG],
    dependencies=[
        Depends(check_collection_exists),
        Depends(verify_master_access)])
async def delete_collection(
    project_id: uuid.UUID,
    collection_id: uuid.UUID
):
    organization_id = get_organization_id()
    return await delete_collection_service(organization_id, project_id, collection_id)

# Get all collections of a project


@router.get(
    "/projects/{project_id}/collections",
    tags=[TAG],
    response_model=List[CollectionResponse],
    dependencies=[Depends(verify_endpoint_access)]
)
async def get_all_collections(
    project_id: uuid.UUID
):
    organization_id = get_organization_id()
    return await get_all_collections_service(organization_id, project_id)

# Get information for a specific collection


@router.get("/projects/{project_id}/collections/{collection_id}",
            tags=[TAG],
            response_model=CollectionResponse,
            dependencies=[Depends(check_collection_exists),
                          Depends(verify_endpoint_access)])
async def get_collection_info(
    project_id: uuid.UUID,
    collection_id: uuid.UUID
):
    organization_id = get_organization_id()
    return await get_collection_info_service(organization_id, project_id, collection_id)
