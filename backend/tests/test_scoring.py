from __future__ import annotations

from app.data.store import DataStore
from app.models.domain import Brawler, GameMap, MapBrawlerViability, PlayerBrawlerState
from app.scoring.score import score_candidates


def _build_store() -> DataStore:
    store = DataStore()
    store.upsert_brawlers(
        [
            Brawler(id=1, name="Shelly", class_name="Fighter", roles=[], global_tier="A"),
            Brawler(id=2, name="Colt", class_name="Sharpshooter", roles=[], global_tier="B"),
        ]
    )
    store.upsert_maps([GameMap(id=101, name="Test Map", mode="Brawl Ball")])
    store.ingest_stats(
        [
            MapBrawlerViability(map_id=101, brawler_id=1, win_rate=0.6, tier_score=80),
            MapBrawlerViability(map_id=101, brawler_id=2, win_rate=0.5, tier_score=60),
        ]
    )
    return store


def test_unavailable_filter() -> None:
    store = _build_store()
    results = score_candidates(
        store=store,
        map_id=101,
        ally_picks=[],
        enemy_picks=[],
        bans=[1],
        pick_order=3,
        roster=None,
        top_n=3,
    )
    assert all(item.brawler_id != 1 for item in results)


def test_roster_boost() -> None:
    store = _build_store()
    roster = [
        PlayerBrawlerState(brawler_id=2, power_level=11, star_power=True, gadget=True, hypercharge=True)
    ]
    results = score_candidates(
        store=store,
        map_id=101,
        ally_picks=[],
        enemy_picks=[],
        bans=[],
        pick_order=3,
        roster=roster,
        top_n=2,
    )
    assert results[0].brawler_id == 1 or results[0].brawler_id == 2
    boosted = next(item for item in results if item.brawler_id == 2)
    assert boosted.breakdown.roster > 0
