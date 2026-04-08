"""
Pydantic schemas for the /status endpoint.
"""

from pydantic import BaseModel


class DatabaseStatus(BaseModel):
    """Connectivity state of the database."""

    reachable: bool


class ServiceStatus(BaseModel):
    """Aggregated operational status of the API and its dependencies."""

    status: str
    version: str
    environment: str
    database: DatabaseStatus
