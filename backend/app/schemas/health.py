"""
Pydantic schemas for the health-check endpoint.
"""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Standard health-check response."""

    status: str
    version: str


class SystemInfo(BaseModel):
    """Additional system information returned when verbose=true."""

    environment: str
    python_version: str
    platform: str


class HealthVerboseResponse(HealthResponse):
    """Extended health-check response including system information."""

    system: SystemInfo
