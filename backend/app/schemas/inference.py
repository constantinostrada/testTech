"""
Pydantic schemas for SageMaker inference requests and responses.
"""

from typing import Any
from pydantic import BaseModel


class InferenceRequest(BaseModel):
    """Payload sent to the SageMaker endpoint."""
    inputs: list[Any]
    parameters: dict[str, Any] | None = None


class InferenceResponse(BaseModel):
    """Structured response from the SageMaker endpoint."""
    predictions: list[Any]
    endpoint: str
    model_name: str | None = None
