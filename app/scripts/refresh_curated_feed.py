#!/usr/bin/env python3
"""Refresh OldTube's shared 2019-and-earlier recommendation cache."""
import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

API_KEY = os.environ.get("YOUTUBE_API_KEY", "").strip()
if not API_KEY:
    raise SystemExit("Missing YOUTUBE_API_KEY repository secret.")

CUTOFF = "2019-12-31T00:00:00Z"
SHELVES = [
    {"title": "Roblox with DenisDaily", "query": "DenisDaily Roblox", "count": 10},
    {"title": "Roblox with GamingWithKev", "query": "GamingWithKev Roblox", "count": 10},
    {"title": "MrBeast", "query": "MrBeast challenge", "count": 10},
    {"title": "MrBeast Christmas", "query": "MrBeast Christmas", "count": 10},
    {"title": "Minecraft", "query": "Minecraft gameplay", "count": 10},
    {"title": "Minecraft vs. Real Life", "query": "Minecraft vs real life", "count": 10},
    {"title": "Family Experiments & Hamster Mazes", "query": "family experiments hamster maze giant experiment", "count": 10},
    {"title": "Coke and Mentos Experiments", "query": "Coke and Mentos giant experiment", "count": 10},
    {"title": "Gaming Songs & Animations", "query": "FNAF Hello Neighbor Minecraft gaming song animation", "count": 10},
    {"title": "Christmas Gaming", "query": "Christmas gaming Roblox Minecraft 2019", "count": 10},
]

def search_videos(query, count):
    params = urllib.parse.urlencode({
        "part": "snippet",
        "type": "video",
        "q": query,
        "maxResults": count,
        "order": "date",
        "publishedBefore": CUTOFF,
        "safeSearch": "moderate",
        "key": API_KEY,
    })
    url = "https://www.googleapis.com/youtube/v3/search?" + params
    request = urllib.request.Request(url, headers={"User-Agent": "OldTubeFeedBuilder/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    results = []
    for item in payload.get("items", []):
        video_id = (item.get("id") or {}).get("videoId")
        snippet = item.get("snippet") or {}
        published = snippet.get("publishedAt", "")
        if video_id and published and published < CUTOFF:
            results.append(item)
    return results

output = {
    "generatedAt": int(time.time()),
    "cutoff": CUTOFF,
    "shelves": {},
}
for shelf in SHELVES:
    print("Fetching:", shelf["title"])
    output["shelves"][shelf["query"]] = search_videos(shelf["query"], shelf["count"])

destination = Path("app/data/curated-feed.json")
destination.parent.mkdir(parents=True, exist_ok=True)
destination.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("Wrote", destination)
