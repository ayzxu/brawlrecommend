# API Specification

## `GET /health`
Returns service status.

Response:
```
{"status": "ok"}
```

## `GET /brawlers`
Returns brawler catalog for UI selection.

## `GET /maps`
Returns available maps and modes.

## `GET /external/brawlers`
Proxies Brawl Stars API `GET /brawlers`.

Requires `BRAWL_API_TOKEN` set in the environment.

## `GET /external/brawlers/{brawler_id}`
Proxies Brawl Stars API `GET /brawlers/{brawler_id}`.

Requires `BRAWL_API_TOKEN` set in the environment.

## `GET /external/players/{player_tag}`
Proxies Brawl Stars API `GET /players/{tag}`.

Examples:
```
/external/players/2PP
/external/players/%232PP
```

Requires `BRAWL_API_TOKEN` set in the environment.

## `POST /ingest/brawlers`
Upsert brawlers into the in-memory store.

Request:
```
{
  "items": [
    {"id": 1, "name": "Shelly", "class_name": "Fighter", "roles": ["anti-tank"]}
  ]
}
```

## `POST /ingest/brawlers/external`
Fetches Supercell `GET /brawlers` and stores the result.

Requires `BRAWL_API_TOKEN` set in the environment.

## `POST /recommend`
Ranked recommendations for a draft state.

Request:
```
{
  "map_id": 101,
  "draft": {
    "ally_picks": [1],
    "enemy_picks": [2],
    "bans": [99],
    "pick_order": 5
  },
  "roster": {
    "brawlers": [
      {"brawler_id": 1, "power_level": 11, "star_power": true, "gadget": true, "hypercharge": false}
    ]
  }
}
```

Response:
```
{
  "map_id": 101,
  "top_picks": [
    {
      "brawler_id": 3,
      "score": 103.0,
      "breakdown": {
        "base": 85,
        "counters": 20,
        "synergy": 0,
        "pick_order": 5,
        "roster": -7,
        "final": 103
      },
      "reasons": ["High map viability", "Counters enemy picks"]
    }
  ]
}
```

## `POST /ingest/stats`
Ingest map viability data.

Request:
```
{
  "items": [
    {"map_id": 101, "brawler_id": 3, "win_rate": 0.62, "tier_score": 85}
  ]
}
```

## `POST /ingest/transcripts`
Ingest expert-derived counters and synergy.

Request:
```
{
  "counters": [{"brawler_id": 3, "target_id": 1, "strength": 0.7}],
  "synergy": [{"brawler_id": 2, "ally_id": 3, "strength": 0.4}]
}
```
