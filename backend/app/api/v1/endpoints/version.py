"""
Version endpoint — exposes package metadata and runtime information.
"""

import sys
import tomllib
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, HTTPException, status

from app.schemas.version import VersionResponse

router = APIRouter()

# Resolve pyproject.toml relative to this file's location:
# app/api/v1/endpoints/version.py → ../../../../pyproject.toml
_PYPROJECT_PATH = Path(__file__).resolve().parents[4] / "pyproject.toml"


@lru_cache(maxsize=1)
def _read_package_metadata() -> dict[str, str]:
    """Read name and version from pyproject.toml. Result is cached after first call."""
    try:
        with _PYPROJECT_PATH.open("rb") as f:
            data = tomllib.load(f)
        project = data.get("project", {})
        return {
            "name": project.get("name", "unknown"),
            "version": project.get("version", "unknown"),
        }
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="pyproject.toml not found",
        ) from exc
    except (KeyError, tomllib.TOMLDecodeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to parse pyproject.toml",
        ) from exc


@router.get(
    "/version",
    response_model=VersionResponse,
    summary="Get application version information",
    tags=["Meta"],
)
async def get_version() -> VersionResponse:
    """Return the package name, version, and Python runtime version."""
    metadata = _read_package_metadata()
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    return VersionResponse(
        version=metadata["version"],
        name=metadata["name"],
        node_version=python_version,
    )
