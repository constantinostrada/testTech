"""
AWS SageMaker inference service.

Usage:
    sagemaker_svc = SageMakerService()
    result = await sagemaker_svc.invoke(payload={"inputs": [...]})
"""

import json
import logging
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from app.core.config import settings

logger = logging.getLogger(__name__)


class SageMakerError(Exception):
    """Raised when a SageMaker invocation fails."""


class SageMakerService:
    """Thin async-compatible wrapper around the SageMaker Runtime client."""

    def __init__(self) -> None:
        self._client = boto3.client(
            "sagemaker-runtime",
            region_name=settings.AWS_DEFAULT_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        )
        self.endpoint_name: str = settings.SAGEMAKER_ENDPOINT_NAME or ""

    def invoke(
        self,
        payload: dict[str, Any],
        content_type: str = "application/json",
        accept: str = "application/json",
        endpoint_name: str | None = None,
    ) -> dict[str, Any]:
        """
        Invoke a SageMaker endpoint synchronously.

        Args:
            payload: The request body (will be JSON-serialised).
            content_type: MIME type of the request body.
            accept: Expected MIME type of the response.
            endpoint_name: Override the default endpoint from config.

        Returns:
            Parsed JSON response body as a dict.

        Raises:
            SageMakerError: On any AWS or serialisation error.
        """
        target = endpoint_name or self.endpoint_name
        if not target:
            raise SageMakerError(
                "No SageMaker endpoint configured. "
                "Set SAGEMAKER_ENDPOINT_NAME in your environment."
            )

        try:
            body = json.dumps(payload)
            response = self._client.invoke_endpoint(
                EndpointName=target,
                ContentType=content_type,
                Accept=accept,
                Body=body,
            )
            result: dict[str, Any] = json.loads(response["Body"].read())
            logger.info("SageMaker invocation succeeded on endpoint %r", target)
            return result
        except (BotoCoreError, ClientError) as exc:
            logger.exception("SageMaker invocation failed: %s", exc)
            raise SageMakerError(str(exc)) from exc
        except json.JSONDecodeError as exc:
            raise SageMakerError(f"Failed to parse SageMaker response: {exc}") from exc

    # ── Convenience: list available endpoints ─────────────────────────────────
    def list_endpoints(self) -> list[str]:
        """Return names of all InService SageMaker endpoints in the region."""
        sm_client = boto3.client(
            "sagemaker",
            region_name=settings.AWS_DEFAULT_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        )
        paginator = sm_client.get_paginator("list_endpoints")
        endpoints: list[str] = []
        for page in paginator.paginate(StatusEquals="InService"):
            endpoints.extend(ep["EndpointName"] for ep in page["Endpoints"])
        return endpoints


# Module-level singleton — import and use directly.
sagemaker_service = SageMakerService()
