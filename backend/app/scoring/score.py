from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple

from app.data.store import DataStore
from app.models.api import RecommendationItem, ScoreBreakdown
from app.models.domain import PlayerBrawlerState


@dataclass(frozen=True)
class ScoringWeights:
    base: float = 1.0
    counter: float = 20.0
    synergy: float = 10.0
    pick_order: float = 5.0
    roster: float = 1.0


GLOBAL_TIER_BONUS = {
    "S": 8.0,
    "A": 5.0,
    "B": 2.0,
    "C": 0.0,
    "D": -2.0,
    "F": -5.0,
}


def _roster_lookup(states: Iterable[PlayerBrawlerState]) -> Dict[int, PlayerBrawlerState]:
    return {state.brawler_id: state for state in states}


def _roster_adjustment(state: PlayerBrawlerState | None) -> float:
    if state is None:
        return 0.0
    adjustment = 0.0
    adjustment += (state.power_level - 9) * 1.5
    if state.power_level < 7:
        adjustment -= 8.0
    if state.star_power:
        adjustment += 2.0
    if state.gadget:
        adjustment += 1.0
    if state.hypercharge:
        adjustment += 3.0
    return adjustment


def _pick_order_adjustment(pick_order: int, base_score: float, counter_sum: float) -> float:
    if pick_order <= 2:
        return 5.0 if base_score >= 80.0 else -5.0
    if pick_order >= 5:
        return 5.0 if counter_sum >= 0.5 else 0.0
    return 0.0


def score_candidates(
    store: DataStore,
    map_id: int,
    ally_picks: List[int],
    enemy_picks: List[int],
    bans: List[int],
    pick_order: int,
    roster: List[PlayerBrawlerState] | None,
    weights: ScoringWeights | None = None,
    top_n: int = 3,
) -> List[RecommendationItem]:
    if weights is None:
        weights = ScoringWeights()

    unavailable = set(ally_picks) | set(enemy_picks) | set(bans)
    roster_map = _roster_lookup(roster or [])

    results: List[RecommendationItem] = []
    for brawler_id, brawler in store.brawlers.items():
        if brawler_id in unavailable:
            continue

        viability = store.get_viability(map_id, brawler_id)
        if viability is None:
            base_score = 50.0
        else:
            base_score = viability.tier_score

        base_score += GLOBAL_TIER_BONUS.get((brawler.global_tier or "").upper(), 0.0)

        counter_sum = sum(
            store.get_counter_strength(brawler_id, enemy_id) for enemy_id in enemy_picks
        )
        synergy_sum = sum(
            store.get_synergy_strength(brawler_id, ally_id) for ally_id in ally_picks
        )

        roster_adjust = _roster_adjustment(roster_map.get(brawler_id))
        pick_adjust = _pick_order_adjustment(pick_order, base_score, counter_sum)

        score = (
            base_score * weights.base
            + counter_sum * weights.counter
            + synergy_sum * weights.synergy
            + pick_adjust * weights.pick_order
            + roster_adjust * weights.roster
        )

        breakdown = ScoreBreakdown(
            base=base_score,
            counters=counter_sum * weights.counter,
            synergy=synergy_sum * weights.synergy,
            pick_order=pick_adjust * weights.pick_order,
            roster=roster_adjust * weights.roster,
            final=score,
        )
        reasons = []
        if base_score >= 80:
            reasons.append("High map viability")
        if counter_sum > 0:
            reasons.append("Counters enemy picks")
        if synergy_sum > 0:
            reasons.append("Synergy with allies")
        if roster_adjust > 0:
            reasons.append("Strong personal upgrades")

        results.append(
            RecommendationItem(
                brawler_id=brawler_id, score=score, breakdown=breakdown, reasons=reasons
            )
        )

    results.sort(key=lambda item: item.score, reverse=True)
    return results[:top_n]
