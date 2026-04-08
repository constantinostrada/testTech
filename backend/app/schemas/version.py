"""
Response schema for the /version endpoint.
"""

from pydantic import BaseModel


class VersionResponse(BaseModel):
    version: str
    name: str
    node_version: str
