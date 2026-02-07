from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, Tuple

from app.models.domain import (
    Brawler,
    CounterEdge,
    GameMap,
    MapBrawlerViability,
    SynergyEdge,
)


@dataclass
class DataStore:
    brawlers: Dict[int, Brawler] = field(default_factory=dict)
    maps: Dict[int, GameMap] = field(default_factory=dict)
    viability: Dict[Tuple[int, int], MapBrawlerViability] = field(default_factory=dict)
    counters: Dict[Tuple[int, int], float] = field(default_factory=dict)
    synergy: Dict[Tuple[int, int], float] = field(default_factory=dict)

    def upsert_brawlers(self, items: Iterable[Brawler]) -> None:
        for item in items:
            self.brawlers[item.id] = item

    def upsert_maps(self, items: Iterable[GameMap]) -> None:
        for item in items:
            self.maps[item.id] = item

    def ingest_stats(self, items: Iterable[MapBrawlerViability]) -> None:
        for item in items:
            key = (item.map_id, item.brawler_id)
            self.viability[key] = item

    def ingest_counters(self, items: Iterable[CounterEdge]) -> None:
        for item in items:
            key = (item.brawler_id, item.target_id)
            self.counters[key] = item.strength

    def ingest_synergy(self, items: Iterable[SynergyEdge]) -> None:
        for item in items:
            key = (item.brawler_id, item.ally_id)
            self.synergy[key] = item.strength

    def get_viability(self, map_id: int, brawler_id: int) -> MapBrawlerViability | None:
        return self.viability.get((map_id, brawler_id))

    def get_counter_strength(self, brawler_id: int, target_id: int) -> float:
        return self.counters.get((brawler_id, target_id), 0.0)

    def get_synergy_strength(self, brawler_id: int, ally_id: int) -> float:
        return self.synergy.get((brawler_id, ally_id), 0.0)


STORE = DataStore()
