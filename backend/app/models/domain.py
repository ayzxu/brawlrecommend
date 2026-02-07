from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class Brawler(BaseModel):
    id: int
    name: str
    class_name: str = Field(..., description="Primary class or archetype")
    roles: List[str] = Field(default_factory=list)
    global_tier: Optional[str] = Field(default=None, description="S/A/B/C/D/F")
    star_powers: List[Dict[str, Any]] = Field(default_factory=list)
    gadgets: List[Dict[str, Any]] = Field(default_factory=list)
    hypercharges: List[Dict[str, Any]] = Field(default_factory=list)


class GameMap(BaseModel):
    id: int
    name: str
    mode: str
    archetype_tags: List[str] = Field(default_factory=list)


class PlayerBrawlerState(BaseModel):
    brawler_id: int
    power_level: int
    star_power: bool = False
    gadget: bool = False
    hypercharge: bool = False


class MapBrawlerViability(BaseModel):
    map_id: int
    brawler_id: int
    win_rate: float = Field(..., ge=0.0, le=1.0)
    tier_score: float = Field(..., ge=0.0, le=100.0)


class CounterEdge(BaseModel):
    brawler_id: int
    target_id: int
    strength: float = Field(..., ge=-1.0, le=1.0, description="-1 strong loss, +1 strong counter")


class SynergyEdge(BaseModel):
    brawler_id: int
    ally_id: int
    strength: float = Field(..., ge=-1.0, le=1.0)
