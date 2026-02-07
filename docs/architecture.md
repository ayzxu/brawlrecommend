# Brawl Draft Recommender Architecture

## Goals
- Provide ranked draft pick recommendations based on map/mode, draft state, and player roster.
- Combine quantitative performance data with expert knowledge to produce explainable results.
- Support a rule-based baseline that can be extended with ML later.

## System Overview
- **Data ingestion** collects and normalizes data from:
  - Brawl Stars API (brawlers, maps/modes, player roster).
  - Community win rate stats (map-specific performance).
  - Expert transcripts or guides (map picks, counters, synergy).
- **Knowledge base** stores:
  - Map viability scores for each brawler.
  - Global meta tiers.
  - Counter and synergy matrices.
- **Scoring engine** ranks available brawlers for a given draft state.
- **API layer** exposes endpoints to query recommendations and update data.

## Data Flow
1. Ingest raw data from API and community sources.
2. Normalize into knowledge base tables.
3. Accept draft state from client.
4. Score all eligible brawlers.
5. Return top picks with explanation breakdown.

## Knowledge Base Tables
- `Brawlers`: id, name, class, roles, global_tier.
- `Maps`: id, name, mode, archetype_tags.
- `MapBrawlerViability`: map_id, brawler_id, win_rate, tier_score.
- `CounterMatrix`: brawler_id, target_id, strength.
- `SynergyMatrix`: brawler_id, ally_id, strength.

## Scoring Components
- **Base viability** from `MapBrawlerViability` + global tier.
- **Counter adjustment** from `CounterMatrix` vs enemy picks.
- **Synergy adjustment** from `SynergyMatrix` vs ally picks.
- **Pick order adjustment** to favor safe early picks and rewarding late picks.
- **Player roster adjustment** from power level and unlocks.
- **Availability filter** to exclude banned or already picked brawlers.

## API Endpoints
- `GET /health` for liveness.
- `GET /brawlers` and `GET /maps` for UI input lists.
- `POST /recommend` for ranked recommendations and explanations.
- `POST /ingest/stats` to update map performance stats.
- `POST /ingest/transcripts` to update expert knowledge tables.

## Explainability
- Return top picks with a breakdown of each score component:
  - base, counters, synergy, pick_order, roster, final.
- Provide a short reason string for each component.

## Extensibility
- The rule-based scoring can be replaced by or combined with an ML model later.
- Knowledge base is abstracted to allow JSON, SQLite, or Postgres.
