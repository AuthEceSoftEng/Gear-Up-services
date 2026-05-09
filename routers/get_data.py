import json
import logging
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Union

from confluent_kafka import Producer
from fastapi import APIRouter, Body, Depends, HTTPException, Query
from pydantic import BaseModel

from config import settings
from dependencies import (
    check_project_exists,
    generate_filter_condition,
    get_organization_id,
    verify_write_access,
)
from utilities.cassandra_connector import get_cassandra_session
from utilities.collection_utils import check_collection_exists, get_collection_by_id, unflatten_data
from utilities.organization_utils import get_organization_by_id
from utilities.project_utils import get_project_by_id

logger = logging.getLogger(__name__)

session = get_cassandra_session()


router = APIRouter(dependencies=[Depends(check_project_exists)])
TAG = "Get Data"


class Filter(BaseModel):
    property_name: str
    operator: str
    property_value: Any
    operands: Optional[List['Filter']] = None


class OrderBy(BaseModel):
    field: str
    order: str  # 'asc' or 'desc'


@router.get(
    "/projects/{project_id}/collections/{collection_id}/get_data",
    tags=[TAG],
    dependencies=[
        Depends(check_collection_exists),
        Depends(verify_write_access)])
async def get_data_from_collection(
    project_id: uuid.UUID,
    collection_id: uuid.UUID,
    attributes: List[str] = Query(None),
    filters: Optional[str] = Query(None),
    order_by: Optional[str] = Query(None),
    nested: bool = Query(True),  # Add parameter to control nested output
    limit: Optional[int] = Query(
        None, description="Maximum number of records to return")
):
    organization_id = get_organization_id()
    # Get names from IDs
    organization_name = get_organization_by_id(
        organization_id).organization_name
    project_name = get_project_by_id(project_id, organization_id).project_name
    collection_name = get_collection_by_id(
        collection_id, project_id, organization_id
    ).collection_name

    # Form the keyspace and table names
    keyspace_name = f'"{organization_name}"'
    table_name = f'"{project_name}_{collection_name}"'

    # Get schema information
    schema_query = """
    SELECT column_name, type
    FROM system_schema.columns
    WHERE keyspace_name=%s AND table_name=%s
    """

    # Debug information
    logger.debug(
        "Looking for schema with: keyspace=%s, table=%s_%s", organization_name, project_name, collection_name)

    # IMPORTANT: For system_schema queries, Cassandra requires EXACT case
    # matching
    rows = session.execute(
        schema_query, (organization_name, f"{project_name}_{collection_name}")
    )
    schema = {row.column_name: row.type for row in rows}

    # If no schema found, try fallbacks with different case combinations
    if not schema:
        logger.debug("No schema found with exact case, trying alternative cases...")

        # Try all lowercase
        rows = session.execute(
            schema_query, (organization_name.lower(), f"{project_name.lower()}_{collection_name.lower()}"))
        schema = {row.column_name: row.type for row in rows}

        # If still empty, check if table exists at all
        if not schema:
            table_query = "SELECT table_name FROM system_schema.tables WHERE keyspace_name=%s"
            tables = [
                r.table_name for r in session.execute(
                    table_query, (organization_name,))]
            logger.debug("Tables in keyspace: %s", tables)

            # Only raise error if we need to validate attributes
            if attributes:
                raise HTTPException(
                    status_code=422,
                    detail=f"Collection '{collection_name}' does not have a defined schema")

    # Validate attributes
    if attributes:
        invalid_attrs = [attr for attr in attributes if attr not in schema]
        if invalid_attrs:
            raise HTTPException(
                status_code=422,
                detail=f"Attributes not in schema: {', '.join(invalid_attrs)}"
            )

    # Build query
    if attributes:
        # Quote each attribute name to handle special characters
        quoted_attributes = [f'"{attr}"' for attr in attributes]
        select_clause = ', '.join(quoted_attributes)
    else:
        select_clause = '*'
    query = f"SELECT {select_clause} FROM {keyspace_name}.{table_name}"

    # Handle filters
    conditions = []
    if filters:
        try:
            filters_data = json.loads(filters)
            # Handle both single filter dict and list of filters
            if isinstance(filters_data, dict):
                # Single filter - check if it has operands (AND/OR) or is a simple filter
                if 'operands' in filters_data:
                    filters_list = [filters_data]
                else:
                    filters_list = [filters_data]
            else:
                filters_list = filters_data
            
            for f in filters_list:
                if f.get('operator', '').lower() in ["or", "and"]:
                    logical_op = f['operator'].upper()
                    logical_conditions = []
                    for operand in f.get("operands", []):
                        filter_condition = generate_filter_condition(
                            operand["property_name"],
                            operand["operator"],
                            operand["property_value"]
                        )
                        # Only add non-empty filter conditions
                        if filter_condition:
                            logical_conditions.append(filter_condition)
                    # Only add logical clause if there are valid conditions
                    if logical_conditions:
                        conditions.append(f"({f' {logical_op} '.join(logical_conditions)})")
                else:
                    filter_condition = generate_filter_condition(
                        f['property_name'],
                        f['operator'],
                        f['property_value']
                    )
                    # Only add non-empty filter conditions
                    if filter_condition:
                        conditions.append(filter_condition)
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=422,
                detail="Invalid filter format"
            )

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ALLOW FILTERING"

    # Execute query
    try:
        results = session.execute(query)
        # Convert results to list
        all_results = []
        for row in results:
            row_dict = {}
            for i, column_name in enumerate(row._fields):
                # Find the original column name from schema that matches this
                # Python identifier
                original_name = column_name
                for schema_col in schema.keys():
                    # Convert schema column name to Python identifier format for comparison
                    # Replace all special characters with underscores (except %
                    # which gets removed)
                    python_identifier = (
                        schema_col
                        .replace('-', '_')
                        .replace('@', '_')
                        # % gets completely removed, not replaced with _
                        .replace('%', '')
                        .replace('.', '_')
                        .replace('/', '_')
                        .replace(':', '_')  # Add colon support
                        .replace(' ', '_')  # Add space support
                        .replace('$', '_')
                    )
                    if python_identifier == column_name:
                        original_name = schema_col
                        break
                # Convert DECIMAL values to float for better JSON serialization
                value = row[i]
                if hasattr(
                        value,
                        '__class__') and 'Decimal' in value.__class__.__name__:
                    value = float(value)
                row_dict[original_name] = value
            all_results.append(row_dict)

        # Handle ordering in Python BEFORE applying limit
        if order_by:
            try:
                order_by_dict = json.loads(order_by)
                if order_by_dict['field'] not in schema:
                    raise HTTPException(
                        status_code=422, detail=f"Order field '{order_by_dict['field']}' not in schema")
                all_results.sort(
                    key=lambda x: x.get(
                        order_by_dict['field']) if x.get(
                        order_by_dict['field']) is not None else "", reverse=(
                        order_by_dict['order'].lower() == "desc"))
            except json.JSONDecodeError:
                raise HTTPException(
                    status_code=422,
                    detail="Invalid order_by format"
                )

        # Apply limit AFTER sorting to get the correct subset
        if limit:
            results_list = all_results[:limit]
        else:
            results_list = all_results

        # Transform results if nested=True
        if nested:
            # For proper unflattening, we need to pass the raw keys as they are
            # since they were already flattened with $ separator during storage
            results_list = [
                unflatten_data(item)
                for item in results_list
            ]
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Database query failed: {str(e)}"
        )

    # Prepare response without pagination metadata
    response = {
        "data": results_list,
        "total_count": len(results_list)
    }

    return response
