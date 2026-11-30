"""Pydantic v2 request/response schemas for /check."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class CheckRequest(BaseModel):
    text: str = Field(..., min_length=20, max_length=50_000)


class CheckResponse(BaseModel):
    label: Literal["real", "fake"]
    confidence: float = Field(..., ge=0.0, le=1.0)
    model_version: str
