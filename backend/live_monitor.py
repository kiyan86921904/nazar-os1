import asyncio
import logging
import os
import urllib.parse
import json
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime, timedelta, timezone
import httpx

import config
from agents.signal_fusion import fetch_live_traffic

logger = logging.getLogger("nazar-os-live-monitor")
PKT = timezone(timedelta(hours=5))

DATA_DIR = Path(__file__).parent / "data"

# Deduplication / Cooldown
last_triggered_time = None
cooldown_period = timedelta(minutes=5)


async def fetch_weather() -> Dict[str, float]:
    """Polls OpenWeather Map API for current Islamabad weather using provided key."""
    logger.info("Polling OpenWeather Map for live weather...")
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={config.ISLAMABAD_LAT}&lon={config.ISLAMABAD_LON}&appid={config.OPENWEATHER_API_KEY}&units=metric"
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(url)
        if resp.status_code == 200:
            data = resp.json()
            temp = float(data.get("main", {}).get("temp", 0.0))
            rain_dict = data.get("rain", {})
            precip = float(rain_dict.get("1h", rain_dict.get("3h", 0.0)))
            logger.info(f"OpenWeather Current: Temp={temp}C, Rain={precip}mm")
            return {"temperature_c": temp, "rainfall_mm": precip}
        else:
            logger.error(f"OpenWeather API returned status {resp.status_code}: {resp.text}")
    except Exception as e:
        logger.error(f"Failed to fetch weather from OpenWeather: {e}")
    return {"temperature_c": 0.0, "rainfall_mm": 0.0}


async def fetch_traffic() -> Dict[str, float]:
    """Polls Google Routes API traffic using signal_fusion helper with random fallback."""
    logger.info("Polling Google Routes for live traffic...")
    routes_api_key = config.GOOGLE_ROUTES_API_KEY
    
    if not routes_api_key or routes_api_key in ("YOUR_GOOGLE_ROUTES_KEY", "YOUR_KEY"):
        logger.warning("Google Routes key is not set. Skipping traffic fetch.")
        return {"congestion_score": 0.0}
        
    try:
        loop = asyncio.get_running_loop()
        traffic = await loop.run_in_executor(None, lambda: fetch_live_traffic(routes_api_key))
        if traffic:
            score = float(traffic.get("congestion_score", 0.0))
            logger.info(f"Google Routes Current: Congestion={score}")
            return {"congestion_score": score}
    except Exception as e:
        logger.error(f"Failed to fetch traffic from Routes API: {e}")
        
    logger.warning("Failed to fetch live traffic. Skipping traffic fallback.")
    return {"congestion_score": 0.0}


async def fetch_news(api_key: str) -> List[Dict[str, Any]]:
    """Polls NewsAPI for Islamabad crisis alerts using provided key."""
    if not api_key or api_key == "YOUR_NEWSAPI_KEY":
        logger.warning("NewsAPI Key is not configured. Skipping news polling.")
        return []
        
    logger.info("Polling NewsAPI for Islamabad crisis alerts...")
    query = "Islamabad AND (" + " OR ".join(config.NEWS_KEYWORDS) + ")"
    url = f"https://newsapi.org/v2/everything?q={urllib.parse.quote(query)}&pageSize=5&apiKey={api_key}"
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(url)
        if resp.status_code == 200:
            articles = resp.json().get("articles", [])
            logger.info(f"NewsAPI Current: Found {len(articles)} matching articles.")
            
            crisis_keywords = ["flood", "heatwave", "earthquake", "fire", "accident", "landslide", "storm", "cyclone", "building collapse", "gas leak", "power outage", "traffic jam", "road block"]
            filtered = []
            for art in articles:
                title = art.get("title", "") or ""
                desc = art.get("description", "") or ""
                combined = f"{title} {desc}".lower()
                if any(kw in combined for kw in crisis_keywords):
                    filtered.append(art)
            logger.info(f"NewsAPI Filtered: Found {len(filtered)} crisis-relevant articles out of {len(articles)}.")
            return filtered
    except Exception as e:
        logger.error(f"Failed to fetch news from NewsAPI: {e}")
    return []


async def fetch_bluesky() -> List[Dict[str, Any]]:
    """Authenticates and polls Bluesky (AT Protocol) search api for Islamabad crisis reports."""
    logger.info("Polling Bluesky for Islamabad posts...")
    handle = config.BSKY_HANDLE
    password = config.BSKY_APP_PASSWORD
    
    if not handle or not password or handle == "YOUR_BSKY_HANDLE":
        logger.warning("Bluesky credentials not configured.")
        return []
        
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            # 1. Create Session
            sess_url = "https://bsky.social/xrpc/com.atproto.server.createSession"
            sess_resp = await client.post(sess_url, json={"identifier": handle, "password": password})
            if sess_resp.status_code != 200:
                logger.error(f"Bluesky session creation failed: {sess_resp.text}")
                return []
                
            token = sess_resp.json().get("accessJwt")
            if not token:
                return []
                
            # 2. Search Islamabad posts
            headers = {"Authorization": f"Bearer {token}"}
            search_url = "https://bsky.social/xrpc/app.bsky.feed.searchPosts?q=Islamabad&limit=10"
            search_resp = await client.get(search_url, headers=headers)
            
            if search_resp.status_code == 200:
                posts = search_resp.json().get("posts", [])
                matching = []
                crisis_keywords = ["flood", "heatwave", "earthquake", "fire", "accident", "landslide", "storm", "cyclone", "building collapse", "gas leak", "power outage", "traffic jam", "road block"]
                for p in posts:
                    text = p.get("record", {}).get("text", "").lower()
                    if any(kw in text for kw in crisis_keywords):
                         matching.append({
                             "id": p.get("uri", ""),
                             "source": "bluesky",
                             "text": p.get("record", {}).get("text", ""),
                             "author": p.get("author", {}).get("handle", ""),
                             "timestamp": p.get("record", {}).get("createdAt", "")
                         })
                logger.info(f"Bluesky: Found {len(matching)} crisis posts.")
                return matching
    except Exception as e:
        logger.error(f"Failed to fetch posts from Bluesky: {e}")
    return []


async def fetch_mastodon() -> List[Dict[str, Any]]:
    """Polls public Mastodon tag timeline for #islamabad and filters for crisis indicators."""
    logger.info("Polling public Mastodon tag timeline #islamabad...")
    url = f"{config.MASTODON_INSTANCE}/api/v1/timelines/tag/islamabad?limit=15"
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(url)
        if resp.status_code == 200:
            statuses = resp.json()
            matching = []
            crisis_keywords = ["flood", "heatwave", "earthquake", "fire", "accident", "landslide", "storm", "cyclone", "building collapse", "gas leak", "power outage", "traffic jam", "road block"]
            for status in statuses:
                content = status.get("content", "").lower()
                if any(kw in content for kw in crisis_keywords):
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(status.get("content", ""), "html.parser")
                    clean_text = soup.get_text()
                    matching.append({
                        "id": str(status.get("id", "")),
                        "source": "mastodon",
                        "text": clean_text,
                        "author": status.get("account", {}).get("acct", ""),
                        "timestamp": status.get("created_at", "")
                    })
            logger.info(f"Mastodon: Found {len(matching)} matching crisis posts.")
            return matching
    except Exception as e:
        logger.error(f"Failed to poll Mastodon tag timeline: {e}")
    return []


async def fetch_reddit() -> List[Dict[str, Any]]:
    """Polls public Reddit subreddits (r/islamabad, r/pakistan) using custom user agents."""
    logger.info("Polling public Reddit subreddits...")
    matching = []
    headers = {"User-Agent": "NazarOS-Crisis-Monitor/1.0"}
    
    for sub in config.REDDIT_SUBREDDITS:
        url = f"https://www.reddit.com/r/{sub}/new.json?limit=10"
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(url, headers=headers)
            if resp.status_code == 200:
                children = resp.json().get("data", {}).get("children", [])
                crisis_keywords = ["flood", "heatwave", "earthquake", "fire", "accident", "landslide", "storm", "cyclone", "building collapse", "gas leak", "power outage", "traffic jam", "road block"]
                for child in children:
                    data = child.get("data", {})
                    title = data.get("title", "")
                    selftext = data.get("selftext", "")
                    combined = f"{title} {selftext}".lower()
                    if any(kw in combined for kw in crisis_keywords):
                        matching.append({
                            "id": data.get("id", ""),
                            "source": f"reddit/r/{sub}",
                            "text": f"{title} - {selftext[:200]}",
                            "author": data.get("author", ""),
                            "timestamp": str(data.get("created_utc", ""))
                        })
        except Exception as e:
            logger.error(f"Failed to poll Reddit r/{sub}: {e}")
    logger.info(f"Reddit: Found {len(matching)} crisis posts.")
    return matching


async def live_monitor_loop(state: Any, stop_event: asyncio.Event, pipeline_callback: Any) -> None:
    """Async background task loop that checks weather, traffic, news, and social feeds."""
    global last_triggered_time
    logger.info("Starting live monitoring loop task...")
    
    news_key = config.NEWSAPI_KEY
    w_count, t_count, n_count, s_count = 0, 0, 0, 0
    step_sleep = 5
    
    try:
        while not stop_event.is_set() and state.live_active:
            state.live_searching = True
            now = datetime.now(tz=PKT)
            triggered, reason = False, ""
            
            # 0. Force Incident Check
            if config.LIVE_MODE_FORCE_INCIDENT:
                triggered, reason = True, "Forced Live Incident via Configuration Flag"
                config.LIVE_MODE_FORCE_INCIDENT = False
                
            # 1. Weather Checks
            if w_count <= 0 and not triggered:
                weather = await fetch_weather()
                if weather["temperature_c"] > config.TEMP_THRESHOLD_C:
                    triggered, reason = True, f"Heatwave detected (Temp={weather['temperature_c']}C > {config.TEMP_THRESHOLD_C}C)"
                elif weather["rainfall_mm"] > config.RAIN_THRESHOLD_MM:
                    triggered, reason = True, f"Flood warning detected (Rain={weather['rainfall_mm']}mm > {config.RAIN_THRESHOLD_MM}mm)"
                w_count = config.WEATHER_POLL_INTERVAL_SEC
            
            # 2. Traffic Checks
            if t_count <= 0 and not triggered:
                traffic = await fetch_traffic()
                if traffic["congestion_score"] > config.TRAFFIC_CONGESTION_THRESHOLD:
                    triggered, reason = True, f"Traffic crisis detected (Congestion={traffic['congestion_score']} > {config.TRAFFIC_CONGESTION_THRESHOLD})"
                t_count = config.TRAFFIC_POLL_INTERVAL_SEC
                
            # 3. News Checks
            if n_count <= 0 and not triggered:
                articles = await fetch_news(news_key)
                if articles:
                    triggered, reason = True, f"News Alert: '{articles[0].get('title')}' matches crisis criteria"
                n_count = config.NEWS_POLL_INTERVAL_SEC

            # 4. Social Listener Polling Checks
            if s_count <= 0 and not triggered:
                bsky_posts = await fetch_bluesky()
                mastodon_posts = await fetch_mastodon()
                reddit_posts = await fetch_reddit()
                
                all_social = bsky_posts + mastodon_posts + reddit_posts
                if len(all_social) >= config.SOCIAL_POST_THRESHOLD:
                    triggered, reason = True, f"Social Media Alert: Found {len(all_social)} crisis posts (threshold={config.SOCIAL_POST_THRESHOLD})"
                    
                    try:
                        social_file = DATA_DIR / "stream_social.json"
                        existing = []
                        if social_file.exists():
                            try:
                                with open(social_file, encoding="utf-8") as f:
                                    existing = json.load(f)
                                    if not isinstance(existing, list):
                                        existing = []
                            except Exception:
                                existing = []
                        
                        from location_extractor import extract_location_from_text
                        for p in all_social:
                            if "location" not in p:
                                loc = extract_location_from_text(p.get("text", ""))
                                p["location"] = loc if loc else "G-10"
                        
                        existing.extend(all_social)
                        existing = existing[-200:]
                        
                        with open(social_file, "w", encoding="utf-8") as f:
                            json.dump(existing, f, indent=2)
                        logger.info(f"Successfully appended live social signals to stream_social.json. Total count: {len(existing)}")
                    except Exception as ex:
                        logger.error(f"Failed to write social signals to stream_social.json: {ex}")
                s_count = config.SOCIAL_POLL_INTERVAL
                
            # 5. Trigger Callback
            if triggered:
                state.live_searching = False
                if last_triggered_time is None or (now - last_triggered_time) > cooldown_period:
                    logger.warning(f"🚨 CRITICAL ALERT TRIGGERED: {reason}!")
                    last_triggered_time = now
                    state.last_trigger_reason = reason
                    state.last_trigger_time = now.strftime("%H:%M:%S")

                    # Write dynamic alerts weather/traffic signals to streams so downstream agents are informed
                    if "Heatwave" in reason or "Flood" in reason:
                        weather_signal = {
                            "id": "wea_live",
                            "source": "weather",
                            "text": f"OpenWeather LIVE: Temperature: {weather['temperature_c']}C, Rainfall: {weather['rainfall_mm']}mm/hr. Alert level RED.",
                            "credibility": 0.95,
                            "timestamp": "T+0:00",
                            "location": "Sector G-10, Islamabad",
                            "temperature_c": weather["temperature_c"],
                            "rainfall_mm_per_hour": weather["rainfall_mm"],
                            "alert_level": "red"
                        }
                        try:
                            with open(DATA_DIR / "stream_weather.json", "w", encoding="utf-8") as f:
                                json.dump([weather_signal], f, indent=2)
                        except Exception as ex:
                            logger.error(f"Failed to write weather stream: {ex}")
                            
                    elif "Traffic" in reason:
                        traffic_signal = {
                            "id": "tra_live",
                            "source": "traffic",
                            "text": f"Google Routes LIVE: congestion={traffic['congestion_score']}, blocked routes near Sector G-10 Markaz.",
                            "credibility": 0.90,
                            "timestamp": "T+0:00",
                            "location": "G-10, Islamabad",
                            "congestion_score": traffic["congestion_score"],
                            "blocked_routes": ["G-10 main boulevard"]
                        }
                        try:
                            with open(DATA_DIR / "stream_traffic.json", "w", encoding="utf-8") as f:
                                json.dump([traffic_signal], f, indent=2)
                        except Exception as ex:
                            logger.error(f"Failed to write traffic stream: {ex}")

                    asyncio.create_task(pipeline_callback())
            else:
                state.live_searching = False
                state.live_incident = None
                try:
                    from websocket_manager import manager
                    await manager.broadcast_no_incident()
                except Exception as e:
                    logger.error(f"Failed to broadcast no incident: {e}")
                    
            # Responsive sleep checking stop_event every second
            for _ in range(step_sleep):
                if stop_event.is_set() or not state.live_active:
                    break
                await asyncio.sleep(1)

            if stop_event.is_set() or not state.live_active:
                logger.info("Clean break from live monitor loop detected via stop event.")
                break
                
            w_count -= step_sleep
            t_count -= step_sleep
            n_count -= step_sleep
            s_count -= step_sleep
            
    except asyncio.CancelledError:
        logger.info("Live monitor loop was cancelled.")
    finally:
        state.live_active = False
        logger.info("Live monitor loop terminated.")


def stop_live_monitoring(stop_event: asyncio.Event) -> None:
    """Stops the live monitoring loop cleanly by setting the stop event."""
    stop_event.set()


# Backward Compatibility
async def start_live_monitoring(interval_config: dict, state: any, pipeline_callback: any) -> None:
    """Legacy wrapper for live monitoring starting."""
    stop_event = asyncio.Event()
    state.stop_event = stop_event
    await live_monitor_loop(state, stop_event, pipeline_callback)
