"""
NAZAR OS - Web Crawler for crises
Searches for crises using SearchAPI.io and classifies relevance using Groq.
PKT timezone (UTC+5).
"""

import json
import re
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone, timedelta
import httpx
import config
from groq_client import GroqClient
from location_extractor import extract_location_from_text

# Use PKT timezone (UTC+5) for all timestamps
PKT = timezone(timedelta(hours=5))

def _get_pkt_timestamp_str() -> str:
    """Get the current time in PKT timezone as formatted string."""
    return datetime.now(tz=PKT).strftime("%Y-%m-%d %H:%M:%S PKT")



async def _query_search_api(q: str) -> Dict[str, Any]:
    """Poll searchapi.io for organic/news results matching query."""
    api_key: str = config.SEARCHAPI_KEY
    if not api_key or api_key == "YOUR_SEARCHAPI_KEY":
        raise ValueError("SearchAPI key is missing or not configured.")

    url: str = "https://www.searchapi.io/api/v1/search"
    params: Dict[str, str] = {
        "engine": "google",
        "q": q,
        "tbm": "nws",
        "api_key": api_key
    }
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url, params=params)
        if resp.status_code != 200:
            raise RuntimeError(f"SearchAPI returned status code {resp.status_code}")
        return resp.json()

def _verify_result_with_groq(title: str, snippet: str) -> Dict[str, Any]:
    """Verify relevance of search result via Groq LLM."""
    groq_client: GroqClient = GroqClient()
    prompt: str = (
        "Does this describe a real urban crisis (flood, heatwave, earthquake, accident, fire, landslide)? "
        "Answer YES/NO. If YES, also output crisis_type, location, and confidence (0.0 to 1.0).\n"
        f"Title: {title}\nSnippet: {snippet}\n\n"
        "Output strictly in valid JSON format as follows (do not include any conversational text):\n"
        '{"is_crisis": true/false, "crisis_type": "flood" | "heatwave" | "earthquake" | "accident" | "fire" | "landslide", "location": "string", "confidence": float}'
    )
    try:
        res: Dict[str, Any] = groq_client.structured_call(prompt)
        if isinstance(res, dict):
            return res
    except Exception as e:
        print(f"Relevance Groq classification error: {e}")
    return {}

def _generate_signals_for_verified(sector: str, ctype: str, title: str, snippet: str, link: str, date: str) -> List[Dict[str, Any]]:
    """Format verified organic article details as E2E telemetry signals."""
    slug: str = sector.replace("-", "").replace(" ", "")
    temp: float = 25.5
    rain: float = 0.0
    if "flood" in ctype.lower() or "rain" in ctype.lower():
        temp, rain = 25.5, 42.0
    elif "heat" in ctype.lower():
        temp, rain = 43.5, 0.0
    
    return [
        {
            "id": f"online_soc_{slug}",
            "source": "social",
            "text": f"NEWS ALERT ({date}): {title}. {snippet} Update: {link}",
            "credibility": 0.90,
            "timestamp": _get_pkt_timestamp_str(),
            "location": f"Sector {sector}, Islamabad"
        },
        {
            "id": f"online_wea_{slug}",
            "source": "weather",
            "text": f"OpenWeather: Islamabad Temperature: {temp}C, Rainfall: {rain}mm/hr.",
            "credibility": 0.95,
            "timestamp": _get_pkt_timestamp_str(),
            "location": f"Sector {sector}, Islamabad",
            "temperature_c": temp,
            "rainfall_mm_per_hour": rain,
            "alert_level": "red" if (rain > 15.0 or temp > 40.0) else "orange"
        },
        {
            "id": f"online_tra_{slug}",
            "source": "traffic",
            "text": f"Google Routes: congestion=0.85 near {sector} Markaz.",
            "credibility": 0.85,
            "timestamp": _get_pkt_timestamp_str(),
            "location": f"{sector}, Islamabad",
            "congestion_score": 0.85,
            "blocked_routes": ["Markaz Road"]
        }
    ]

async def search_online_crises(query: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Search online crises via SearchAPI and filter via Groq.
    Falls back to simulated crisis generator on any failure.
    """
    q_str: str = query or "crisis Islamabad flood heatwave earthquake"
    # Enhance the query to target real-time tracking websites if not already specified
    enhanced_q_str = f"{q_str} (site:earthquaketrack.com OR site:floodlist.com OR site:reliefweb.int OR news)"
    parsed_results = []
    try:
        data: Dict[str, Any] = await _query_search_api(enhanced_q_str)
        # Check both news_results and organic_results to be robust
        results: List[Dict[str, Any]] = data.get("news_results", []) or data.get("organic_results", [])
        
        for item in results[:5]:
            title: str = item.get("title", "")
            snippet: str = item.get("snippet", "")
            link: str = item.get("link", item.get("url", ""))
            date: str = item.get("date", "recently")
            
            verified: Dict[str, Any] = _verify_result_with_groq(title, snippet)
            if verified.get("is_crisis") and verified.get("location"):
                loc: str = verified.get("location", "G-10")
                ctype: str = verified.get("crisis_type", "urban_flood")
                conf: float = float(verified.get("confidence", 0.85))
                sector: str = extract_location_from_text(loc)
                if sector == "Unknown sector":
                    sector = extract_location_from_text(title + " " + snippet)
                if sector == "Unknown sector":
                    sector = loc # Use the dynamic location if extraction fails
                
                parsed_results.append({
                    "title": title,
                    "url": link,
                    "snippet": snippet,
                    "date": date,
                    "crisis_type": ctype,
                    "location": sector,
                    "confidence": conf
                })
        
        if parsed_results:
            return parsed_results
    except Exception as e:
        print(f"Online crisis search failed: {e}. Returning empty list.")
        
    return []

async def fetch_specialized_crisis_sites() -> List[Dict[str, Any]]:
    """Scrapes earthquaketrack.com and floodlist.com and extracts events using regex and Groq."""
    results = []
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get("https://earthquaketrack.com/pk-08-islamabad/recent")
            if resp.status_code == 200:
                # Use regex to find text snippets
                snippets = re.findall(r'<div class="text-muted">(.*?)</div>', resp.text)
                if snippets:
                    prompt = f"Does '{snippets[0]}' describe a recent earthquake in Islamabad? Output JSON: {{\"is_crisis\": true/false, \"location\": \"string\", \"magnitude\": float}}"
                    groq_client = GroqClient()
                    res = groq_client.structured_call(prompt)
                    if res and res.get("is_crisis"):
                        results.append({
                            "title": "Earthquake Detected",
                            "url": "https://earthquaketrack.com/pk-08-islamabad/recent",
                            "snippet": snippets[0],
                            "date": _get_pkt_timestamp_str(),
                            "crisis_type": "earthquake",
                            "location": res.get("location", "Islamabad"),
                            "confidence": 0.90
                        })
    except Exception as e:
        print(f"Failed to scrape Earthquake Track: {e}")
        
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get("https://floodlist.com/tag/pakistan")
            if resp.status_code == 200:
                snippets = re.findall(r'<p>(.*?)</p>', resp.text)
                if snippets:
                    prompt = f"Does '{snippets[0]}' describe a recent flood in Islamabad or Pakistan? Output JSON: {{\"is_crisis\": true/false, \"location\": \"string\"}}"
                    groq_client = GroqClient()
                    res = groq_client.structured_call(prompt)
                    if res and res.get("is_crisis"):
                        results.append({
                            "title": "Flood Alert",
                            "url": "https://floodlist.com/tag/pakistan",
                            "snippet": snippets[0],
                            "date": _get_pkt_timestamp_str(),
                            "crisis_type": "urban_flood",
                            "location": res.get("location", "Islamabad"),
                            "confidence": 0.88
                        })
    except Exception as e:
        print(f"Failed to scrape Flood List: {e}")

    return results
