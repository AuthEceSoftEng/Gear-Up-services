"""Main FastAPI application entry point.

This module initializes the FastAPI application and registers all routers
for the Nostradamus IoTO API platform.
"""

from fastapi import FastAPI
from config import settings
from routers import (
    auth, organization, project, project_keys, collections,
    send_data, get_data, get_data_stats, delete_data, 
)
app = FastAPI(
    title=settings.app_name,
    version="1.0.1",  # Change version here
    description=(
        "The Nostradamus IoTO API provides endpoints for managing "
        "the Nostradamus IoTO platform."
    ),
)

# app.include_router(managerial.router)
app.include_router(auth.router, prefix="/api/v1")
app.include_router(organization.router, prefix="/api/v1")
app.include_router(project.router, prefix="/api/v1")
app.include_router(project_keys.router, prefix="/api/v1")
app.include_router(collections.router, prefix="/api/v1")
app.include_router(send_data.router, prefix="/api/v1")
app.include_router(get_data.router, prefix="/api/v1")
app.include_router(delete_data.router, prefix="/api/v1")
app.include_router(get_data_stats.router, prefix="/api/v1")
