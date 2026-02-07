from __future__ import annotations

from typing import List

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.data.store import STORE
from app.models.api import (
    IngestBrawlersRequest,
    IngestStatsRequest,
    IngestTranscriptsRequest,
    RecommendRequest,
    RecommendResponse,
)
from app.models.domain import Brawler, CounterEdge, GameMap, MapBrawlerViability, SynergyEdge
from app.scoring.score import score_candidates
from app.services.brawl_api import fetch_brawler, fetch_brawlers, fetch_player


app = FastAPI(title="Brawl Draft Recommender")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173", "http://127.0.0.1:5500"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _seed_minimal_data() -> None:
    if STORE.brawlers or STORE.maps:
        return
    STORE.upsert_brawlers(
        [
            Brawler(id=1, name="Shelly", class_name="Fighter", roles=["anti-tank"], global_tier="A"),
            Brawler(id=2, name="Colt", class_name="Sharpshooter", roles=["wallbreak"], global_tier="B"),
            Brawler(id=3, name="Spike", class_name="Damage", roles=["tank shred"], global_tier="S"),
        ]
    )
    STORE.upsert_maps([GameMap(id=101, name="Training Grounds", mode="Brawl Ball")])
    STORE.ingest_stats(
        [
            MapBrawlerViability(map_id=101, brawler_id=1, win_rate=0.55, tier_score=70),
            MapBrawlerViability(map_id=101, brawler_id=2, win_rate=0.50, tier_score=60),
            MapBrawlerViability(map_id=101, brawler_id=3, win_rate=0.62, tier_score=85),
        ]
    )


@app.on_event("startup")
def _startup() -> None:
    _seed_minimal_data()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/")
def root() -> dict:
    return {
        "service": "brawl-draft-recommender",
        "status": "ok",
        "endpoints": [
            "/health",
            "/brawlers",
            "/maps",
            "/recommend",
            "/external/brawlers",
            "/external/brawlers/{brawler_id}",
            "/external/players/{player_tag}",
            "/ingest/brawlers",
            "/ingest/brawlers/external",
        ],
    }


@app.get("/brawlers")
def list_brawlers() -> List[dict]:
    return [b.model_dump() for b in STORE.brawlers.values()]


@app.get("/maps")
def list_maps() -> List[dict]:
    return [m.model_dump() for m in STORE.maps.values()]


def _normalize_brawler(raw: dict) -> Brawler:
    if "id" not in raw or "name" not in raw:
        raise ValueError("Brawler requires id and name")
    class_name = raw.get("class_name")
    if not class_name and isinstance(raw.get("class"), dict):
        class_name = raw["class"].get("name")
    if not class_name and isinstance(raw.get("class"), str):
        class_name = raw.get("class")
    return Brawler(
        id=int(raw["id"]),
        name=str(raw["name"]),
        class_name=class_name or "Unknown",
        roles=list(raw.get("roles") or []),
        global_tier=raw.get("global_tier"),
        star_powers=list(raw.get("starPowers") or raw.get("star_powers") or []),
        gadgets=list(raw.get("gadgets") or []),
        hypercharges=list(raw.get("hypercharges") or raw.get("hyperCharges") or []),
    )


@app.get("/external/brawlers")
def external_brawlers() -> dict:
    try:
        return fetch_brawlers()
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        raise HTTPException(status_code=status, detail=exc.response.text) from exc


@app.get("/external/brawlers/{brawler_id}")
def external_brawler(brawler_id: int) -> dict:
    try:
        return fetch_brawler(brawler_id)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        raise HTTPException(status_code=status, detail=exc.response.text) from exc


@app.get("/external/players/{player_tag}")
def external_player(player_tag: str) -> dict:
    try:
        return fetch_player(player_tag)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        raise HTTPException(status_code=status, detail=exc.response.text) from exc


@app.post("/recommend", response_model=RecommendResponse)
def recommend(request: RecommendRequest) -> RecommendResponse:
    if request.map_id not in STORE.maps:
        raise HTTPException(status_code=404, detail="Unknown map")

    top_picks = score_candidates(
        store=STORE,
        map_id=request.map_id,
        ally_picks=request.draft.ally_picks,
        enemy_picks=request.draft.enemy_picks,
        bans=request.draft.bans,
        pick_order=request.draft.pick_order,
        roster=(request.roster.brawlers if request.roster else None),
        top_n=3,
    )
    return RecommendResponse(map_id=request.map_id, top_picks=top_picks)


@app.post("/ingest/brawlers")
def ingest_brawlers(request: IngestBrawlersRequest) -> dict:
    try:
        items = [_normalize_brawler(item) for item in request.items]
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    STORE.upsert_brawlers(items)
    return {"ingested": len(items)}


@app.post("/ingest/brawlers/external")
def ingest_brawlers_external() -> dict:
    try:
        payload = fetch_brawlers()
        items = payload.get("items", [])
        brawlers = [_normalize_brawler(item) for item in items]
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        raise HTTPException(status_code=status, detail=exc.response.text) from exc
    STORE.upsert_brawlers(brawlers)
    return {"ingested": len(brawlers)}


@app.post("/ingest/stats")
def ingest_stats(request: IngestStatsRequest) -> dict:
    items = [MapBrawlerViability(**item) for item in request.items]
    STORE.ingest_stats(items)
    return {"ingested": len(items)}


@app.post("/ingest/transcripts")
def ingest_transcripts(request: IngestTranscriptsRequest) -> dict:
    counter_edges = [CounterEdge(**item) for item in request.counters]
    synergy_edges = [SynergyEdge(**item) for item in request.synergy]
    STORE.ingest_counters(counter_edges)
    STORE.ingest_synergy(synergy_edges)
    return {"counters": len(counter_edges), "synergy": len(synergy_edges)}
