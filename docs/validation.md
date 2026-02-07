# Validation and Testing

## Unit tests
- `test_unavailable_filter` ensures banned/picked brawlers are excluded.
- `test_roster_boost` ensures roster upgrades contribute positive score.

## Scoring sanity checks
- Verify top picks align with known cheat sheets for a given map.
- Spot-check counter and synergy effects with curated scenarios.

## Data quality checks
- Validate all map and brawler ids exist before ingestion.
- Clamp counter/synergy strengths to [-1, 1].
- Ensure tier scores are within 0..100.
