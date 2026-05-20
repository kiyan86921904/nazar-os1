import logging
import urllib.parse
from typing import Dict, Any
import httpx
from bs4 import BeautifulSoup
from google.cloud import vision

# Setup Logger
logger = logging.getLogger("nazar-os-social-link-analyzer")

CRISIS_KEYWORDS = {
    "flood", "water", "inundation", "submerged", "rain", "storm", "puddle",
    "fire", "smoke", "accident", "crash", "collision", "landslide", "rubble",
    "earthquake", "damage", "rupture", "emergency", "crisis", "heat", "heatwave",
    "flame", "explosion", "building collapse", "power outage", "gas leak"
}

# Newspaper3k Import
NEWSPAPER_AVAILABLE = False
try:
    from newspaper import Article
    NEWSPAPER_AVAILABLE = True
    logger.info("Newspaper3k library imported successfully.")
except ImportError:
    logger.warning("Newspaper3k could not be imported. Using BeautifulSoup fallback.")


def extract_article_fallback(url: str, base_result: Dict[str, Any]) -> Dict[str, Any]:
    """BeautifulSoup fallback to extract title and text paragraphs."""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (NazarOS Crisis Scraper)"}
        with httpx.Client(timeout=10.0) as client:
            response = client.get(url, headers=headers)
            response.raise_for_status()
            
        soup = BeautifulSoup(response.text, 'html.parser')
        base_result["title"] = (soup.find("title").get_text() if soup.find("title") else "").strip()
        
        paragraphs = soup.find_all("p")
        base_result["text"] = " ".join([p.get_text().strip() for p in paragraphs if len(p.get_text().strip()) > 15])
        
        og_img = soup.find("meta", property="og:image") or soup.find("meta", attrs={"name": "twitter:image"})
        if og_img and og_img.get("content"):
            base_result["top_image_url"] = og_img["content"]
            
    except Exception as e:
        logger.error(f"BeautifulSoup fallback scraper failed for {url}: {e}")
        
    return base_result


def extract_article(url: str) -> Dict[str, Any]:
    """Fetches and parses a URL using newspaper or BeautifulSoup fallback."""
    domain = urllib.parse.urlparse(url).netloc.lower()
    result = {
        "title": "",
        "text": "",
        "top_image_url": "",
        "domain": domain
    }
    
    if NEWSPAPER_AVAILABLE:
        try:
            article = Article(url)
            article.download()
            article.parse()
            result["title"] = article.title
            result["text"] = article.text
            result["top_image_url"] = article.top_image
            return result
        except Exception as e:
            logger.warning(f"newspaper3k parsing failed: {e}. Trying BeautifulSoup fallback...")
            
    return extract_article_fallback(url, result)


def download_image(url: str) -> bytes:
    """Downloads an image from a URL and returns raw bytes (10s timeout)."""
    if not url:
        return b""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (NazarOS Crisis Scraper)"}
        with httpx.Client(timeout=10.0) as client:
            response = client.get(url, headers=headers)
            response.raise_for_status()
            return response.content
    except Exception as e:
        logger.error(f"Failed to download image from {url}: {e}")
        return b""


def analyze_image_bytes_with_labels(image_bytes: bytes) -> Dict[str, Any]:
    """Runs Google Cloud Vision API on image bytes and returns crisis label metadata."""
    result = {
        "vision_confidence": 0.0,
        "labels": [],
        "crisis_labels": []
    }
    if not image_bytes:
        return result
    try:
        import config
        client = vision.ImageAnnotatorClient(client_options={"api_key": config.GOOGLE_CLOUD_VISION_API_KEY})
        image = vision.Image(content=image_bytes)
        response = client.label_detection(image=image)
        labels = response.label_annotations

        result["labels"] = [
            {"description": label.description, "score": float(label.score)}
            for label in labels
        ]
        result["crisis_labels"] = [
            item for item in result["labels"]
            if any(kw in item["description"].lower() for kw in CRISIS_KEYWORDS)
        ]
        matching_scores = [item["score"] for item in result["crisis_labels"]]
        result["vision_confidence"] = float(max(matching_scores)) if matching_scores else 0.0
        return result
        
    except Exception as e:
        logger.error(f"Vision API analysis failed: {e}")
        return result


def analyze_image_bytes(image_bytes: bytes) -> float:
    """Backward-compatible confidence-only Vision helper."""
    return float(analyze_image_bytes_with_labels(image_bytes).get("vision_confidence", 0.0))


def analyze_social_link(url: str) -> Dict[str, Any]:
    """Orchestrates URL extraction, credibility checking, and Vision API analysis."""
    article_data = extract_article(url)
    domain = article_data["domain"]
    
    trusted_list = {"bbc.com", "dawn.com", "geo.tv"}
    is_trusted = any(auth_domain in domain for auth_domain in trusted_list)
    credibility = 0.95 if is_trusted else 0.75
    
    raw_text = article_data["text"]
    observation = raw_text[:500] if raw_text else f"Shared link from domain: {domain}"
    
    vision_confidence = 0.0
    vision_labels = []
    crisis_labels = []
    top_image_url = article_data.get("top_image_url")
    if top_image_url:
        image_bytes = download_image(top_image_url)
        if image_bytes:
            vision_result = analyze_image_bytes_with_labels(image_bytes)
            vision_confidence = vision_result["vision_confidence"]
            vision_labels = vision_result["labels"]
            crisis_labels = vision_result["crisis_labels"]
            
    reasoning_trace = f"Scraped {domain}. Trusted={is_trusted}. Vision confidence score={vision_confidence:.4f}."
    
    return {
        "source": "social_link",
        "credibility": credibility,
        "observation": observation,
        "vision_confidence": vision_confidence,
        "vision_labels": vision_labels,
        "crisis_labels": crisis_labels,
        "original_url": url,
        "image_url": top_image_url,
        "reasoning_trace": reasoning_trace
    }
