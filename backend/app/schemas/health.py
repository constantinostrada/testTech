"""
Health-check response schema.
"""

from datetime import datetime
from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    uptime: float       # seconds the process has been running
    timestamp: datetime  # UTC time of the response
