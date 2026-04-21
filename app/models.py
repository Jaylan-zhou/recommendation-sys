from __future__ import annotations

from typing import List

from pydantic import BaseModel


class MatchedSegment(BaseModel):
    content: str
    chunk_position: int
    job_name: str
    job_summary: str
    similarity: float


class RecommendResponse(BaseModel):
    success: bool
    query_preview: str
    matches: List[MatchedSegment]


class HealthResponse(BaseModel):
    status: str
    document_count: int
    segment_count: int
    model_loaded: bool
