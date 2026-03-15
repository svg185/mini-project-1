from __future__ import annotations

from dataclasses import dataclass
from html import unescape
from typing import Dict, List
import re
from urllib.parse import quote

import requests


WIKIPEDIA_API_URL = "https://en.wikipedia.org/w/api.php"
USER_AGENT = "Searchly/1.0 (MediaWiki Action API integration)"


class SearchAPIError(Exception):
    """Raised when the Wikipedia search call fails."""


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str
    summary: str
    word_count: int
    last_updated: str
    thumbnail: str | None = None


def _clean_text(value: str) -> str:
    text = re.sub(r"<.*?>", "", value or "")
    text = unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def _request(params: Dict[str, object]) -> dict:
    try:
        response = requests.get(
            WIKIPEDIA_API_URL,
            params={
                "format": "json",
                "origin": "*",
                **params,
            },
            headers={"User-Agent": USER_AGENT},
            timeout=8,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        raise SearchAPIError("Wikipedia API is not reachable right now.") from exc


def _search_pages(query: str, max_results: int) -> List[dict]:
    payload = _request(
        {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "srlimit": max_results,
            "utf8": 1,
        }
    )
    return payload.get("query", {}).get("search", [])


def _fetch_page_details(titles: List[str]) -> Dict[str, dict]:
    if not titles:
        return {}

    payload = _request(
        {
            "action": "query",
            "prop": "info|extracts|pageimages",
            "inprop": "url",
            "exintro": 1,
            "explaintext": 1,
            "exsentences": 2,
            "piprop": "thumbnail",
            "pithumbsize": 180,
            "redirects": 1,
            "titles": "|".join(titles),
        }
    )

    pages = payload.get("query", {}).get("pages", {})
    details: Dict[str, dict] = {}
    for page in pages.values():
        title = (page.get("title") or "").strip()
        if title:
            details[title] = page
    return details


def fetch_search_results(query: str, max_results: int = 10) -> List[SearchResult]:
    search_items = _search_pages(query=query, max_results=max_results)
    if not search_items:
        return []

    titles = [(item.get("title") or "").strip() for item in search_items]
    titles = [title for title in titles if title]
    page_details = _fetch_page_details(titles)

    results: List[SearchResult] = []
    for item in search_items:
        title = (item.get("title") or "").strip()
        if not title:
            continue

        details = page_details.get(title, {})
        snippet = _clean_text(item.get("snippet", ""))
        summary = _clean_text(details.get("extract", ""))
        canonical_url = details.get("canonicalurl") or details.get("fullurl") or f"https://en.wikipedia.org/wiki/{quote(title.replace(' ', '_'))}"
        thumbnail = (details.get("thumbnail") or {}).get("source")

        results.append(
            SearchResult(
                title=title,
                url=canonical_url,
                snippet=snippet or summary or "No summary available.",
                summary=summary,
                word_count=int(item.get("wordcount") or 0),
                last_updated=(item.get("timestamp") or "").replace("T", " ").replace("Z", ""),
                thumbnail=thumbnail,
            )
        )

    return results
