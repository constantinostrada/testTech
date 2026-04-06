"""
SageMaker inference endpoints.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.inference import InferenceRequest, InferenceResponse
from app.services.sagemaker import SageMakerError, sagemaker_service

router = APIRouter()


@router.post(
    "/predict",
    response_model=InferenceResponse,
    summary="Run inference via SageMaker endpoint",
)
async def predict(
    request: InferenceRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> InferenceResponse:
    """
    Forward the request payload to the configured SageMaker endpoint
    and return the model predictions.
    """
    try:
        raw = sagemaker_service.invoke(payload=request.model_dump(exclude_none=True))
    except SageMakerError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"SageMaker error: {exc}",
        ) from exc

    return InferenceResponse(
        predictions=raw.get("predictions", [raw]),
        endpoint=sagemaker_service.endpoint_name,
    )


@router.get("/endpoints", summary="List available SageMaker endpoints (admin)")
async def list_endpoints(
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> dict:
    if not current_user.is_superuser:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough privileges")
    try:
        endpoints = sagemaker_service.list_endpoints()
    except SageMakerError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    return {"endpoints": endpoints}
