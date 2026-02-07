from __future__ import annotations

import os
from typing import Any, Dict
from urllib.parse import quote

import httpx
from dotenv import load_dotenv


BASE_URL = "https://api.brawlstars.com/v1"

load_dotenv()


def _get_token() -> str:
    token = os.getenv("BRAWL_API_TOKEN")
    if not token:
        raise RuntimeError("BRAWL_API_TOKEN not set")
    return token


def _client() -> httpx.Client:
    token = _get_token()
    return httpx.Client(
        base_url=BASE_URL,
        headers={"Authorization": f"Bearer {token}"},
        timeout=15.0,
    )


def fetch_brawlers() -> Dict[str, Any]:
    with _client() as client:
        response = client.get("/brawlers")
        response.raise_for_status()
        return response.json()


def fetch_brawler(brawler_id: int) -> Dict[str, Any]:
    with _client() as client:
        response = client.get(f"/brawlers/{brawler_id}")
        response.raise_for_status()
        return response.json()


def fetch_player(player_tag: str) -> Dict[str, Any]:
    tag = player_tag.strip().upper()
    if not tag.startswith("#"):
        tag = f"#{tag}"
    encoded_tag = quote(tag, safe="")
    with _client() as client:
        response = client.get(f"/players/{encoded_tag}")
        response.raise_for_status()
        return response.json()
