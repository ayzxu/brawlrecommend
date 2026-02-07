from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field

from app.models.domain import PlayerBrawlerState


class DraftState(BaseModel):
    ally_picks: List[int] = Field(default_factory=list)
    enemy_picks: List[int] = Field(default_factory=list)
    bans: List[int] = Field(default_factory=list)
    pick_order: int = Field(..., ge=1, le=6, description="1..6 within a 3v3 draft")


class PlayerRoster(BaseModel):
    brawlers: List[PlayerBrawlerState] = Field(default_factory=list)


class RecommendRequest(BaseModel):
    map_id: int
    draft: DraftState
    roster: Optional[PlayerRoster] = None


class ScoreBreakdown(BaseModel):
    base: float
    counters: float
    synergy: float
    pick_order: float
    roster: float
    final: float


class RecommendationItem(BaseModel):
    brawler_id: int
    score: float
    breakdown: ScoreBreakdown
    reasons: List[str] = Field(default_factory=list)


class RecommendResponse(BaseModel):
    map_id: int
    top_picks: List[RecommendationItem]


class IngestStatsRequest(BaseModel):
    items: List[dict] = Field(default_factory=list, description="List of map viability entries")


class IngestBrawlersRequest(BaseModel):
    items: List[dict] = Field(default_factory=list, description="List of brawlers")


class IngestTranscriptsRequest(BaseModel):
    map_recommendations: List[dict] = Field(
        default_factory=list, description="Map-to-brawler recommendations"
    )
    counters: List[dict] = Field(default_factory=list, description="Counter edges")
    synergy: List[dict] = Field(default_factory=list, description="Synergy edges")
