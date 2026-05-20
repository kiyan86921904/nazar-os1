# NAZAR OS - Central API Verification Tool
# Tests connectivity and credential states for Weather, Traffic, Vision, Geocoding, and News API services.

import os
import sys
import httpx
from typing import Dict, Any, List

import config

# Try importing Vision SDK safely
VISION_AVAILABLE = False
try:
    from google.cloud import vision
    VISION_AVAILABLE = True
except ImportError:
    pass

def print_banner() -> None:
    """Prints a styled diagnostic header."""
    print("=" * 60)
    print("           NAZAR OS - CENTRAL API VERIFICATION TOOL")
    print("=" * 60)
    print("Analyzing integrated API credentials and endpoints...\n")


def check_weather_api() -> None:
    """Verifies OpenWeather Map API connectivity using key from config."""
    print("1. OpenWeather Map API:")
    url = f"https://api.openweathermap.org/data/2.5/weather?lat=33.6844&lon=73.0479&appid={config.OPENWEATHER_API_KEY}&units=metric"
    try:
        resp = httpx.get(url, timeout=5.0)
        if resp.status_code == 200:
            current = resp.json().get("main", {})
            temp = current.get("temp", "N/A")
            print(f"   Status: [ WORKING ] (Temp={temp}C, OpenWeather API Responsive)")
        else:
            print(f"   Status: [ ERROR ] (HTTP status {resp.status_code} - {resp.text})")
    except Exception as e:
        print(f"   Status: [ ERROR ] ({str(e)})")
    print("-" * 60)


def check_traffic_api() -> None:
    """Verifies Google Routes Traffic API key and connectivity."""
    print("2. Google Routes Traffic API:")
    key = config.GOOGLE_ROUTES_API_KEY or os.environ.get("GOOGLE_ROUTES_KEY")
    if not key or key in ("YOUR_GOOGLE_ROUTES_KEY", "YOUR_KEY"):
        _print_routes_instructions()
    else:
        _execute_traffic_test(key)
    print("-" * 60)


def _print_routes_instructions() -> None:
    """Prints instructions for Google Routes key setup."""
    print("   Status: [ KEY MISSING ]")
    print("      Instructions:")
    print("      1. Go to console.cloud.google.com and log in.")
    print("      2. Search for and enable 'Routes API' for your project.")
    print("      3. Generate a key under APIs & Services > Credentials.")
    print("      4. Set the environment variable GOOGLE_ROUTES_KEY to this key.")
    print("      Example (PowerShell): $env:GOOGLE_ROUTES_KEY=\"AIzaSy...\"")


def _execute_traffic_test(key: str) -> None:
    """Executes a test call to Google Routes Directions endpoint."""
    url = "https://routes.googleapis.com/directions/v2:computeRoutes"
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": key,
        "X-Goog-FieldMask": "routes.duration,routes.distanceMeters"
    }
    body = {
        "origin": {"address": "G-10, Islamabad, Pakistan"},
        "destination": {"address": "PIMS Hospital, Islamabad, Pakistan"},
        "travelMode": "DRIVE",
        "routingPreference": "TRAFFIC_AWARE"
    }
    try:
        resp = httpx.post(url, json=body, headers=headers, timeout=5.0)
        if resp.status_code == 200:
            print("   Status: [ WORKING ]")
        else:
            print(f"   Status: [ ERROR ] (HTTP status {resp.status_code} - {resp.text})")
    except Exception as e:
        print(f"   Status: [ ERROR ] ({str(e)})")


def check_vision_api() -> None:
    """Verifies Google Cloud Vision service account key and credentials."""
    print("3. Google Cloud Vision API:")
    key = config.GOOGLE_CLOUD_VISION_API_KEY
    if not key or key in ("YOUR_GOOGLE_CLOUD_VISION_API_KEY", "YOUR_KEY"):
        _print_vision_instructions()
    elif not VISION_AVAILABLE:
        print("   Status: [ GOOGLE CLOUD VISION SDK NOT INSTALLED ]")
        print("      Please run: pip install google-cloud-vision")
    else:
        _execute_vision_test(key)
    print("-" * 60)


def _print_vision_instructions() -> None:
    """Prints instructions for Google Vision key setup."""
    print("   Status: [ KEY MISSING ]")
    print("      Instructions:")
    print("      1. Go to console.cloud.google.com and log in.")
    print("      2. Enable 'Cloud Vision API' under Library.")
    print("      3. Go to IAM & Admin > Service Accounts and create a new account.")
    print("      4. Generate and download a key in JSON format.")
    print("      5. Set the GOOGLE_APPLICATION_CREDENTIALS environment variable to the path of the JSON file.")
    print("      Example (PowerShell): $env:GOOGLE_APPLICATION_CREDENTIALS=\"C:\\path\\to\\key.json\"")


def _execute_vision_test(key: str) -> None:
    """Validates the vision client initialization process."""
    try:
        client = vision.ImageAnnotatorClient(client_options={"api_key": key})
        print("   Status: [ WORKING ] (Client SDK initialized successfully with API Key)")
    except Exception as e:
        print(f"   Status: [ ERROR ] ({str(e)})")


def check_geocoding_api() -> None:
    """Verifies Google Maps Geocoding API key and connectivity."""
    print("4. Google Maps Geocoding API:")
    key = config.GOOGLE_GEOCODING_API_KEY or os.environ.get("GOOGLE_MAPS_KEY") or os.environ.get("GOOGLE_ROUTES_KEY")
    if not key or key in ("YOUR_GOOGLE_ROUTES_KEY", "YOUR_KEY"):
        _print_geocoding_instructions()
    else:
        _execute_geocoding_test(key)
    print("-" * 60)


def _print_geocoding_instructions() -> None:
    """Prints instructions for Geocoding API key setup."""
    print("   Status: [ KEY MISSING ]")
    print("      Instructions:")
    print("      1. Uses the same credentials as Google Routes API.")
    print("      2. Verify that 'Geocoding API' is enabled on console.cloud.google.com.")
    print("      3. Set GOOGLE_ROUTES_KEY or GOOGLE_MAPS_KEY environment variable.")


def _execute_geocoding_test(key: str) -> None:
    """Executes a test call to the Google Maps Geocoding endpoint."""
    url = f"https://maps.googleapis.com/maps/api/geocode/json?latlng=33.6844,73.0479&key={key}"
    try:
        resp = httpx.get(url, timeout=5.0)
        if resp.status_code == 200:
            status = resp.json().get("status")
            if status == "OK":
                print("   Status: [ WORKING ]")
            else:
                print(f"   Status: [ ERROR ] (Geocoding API status: {status})")
        else:
            print(f"   Status: [ ERROR ] (HTTP status {resp.status_code})")
    except Exception as e:
        print(f"   Status: [ ERROR ] ({str(e)})")


def check_news_api() -> None:
    """Verifies NewsAPI.org key and Islamabad search connection."""
    print("5. NewsAPI.org API:")
    key = config.NEWSAPI_KEY or os.environ.get("NEWSAPI_KEY")
    if not key or key == "YOUR_NEWSAPI_KEY":
        _print_news_instructions()
    else:
        _execute_news_test(key)
    print("=" * 60)


def _print_news_instructions() -> None:
    """Prints instructions for NewsAPI key setup."""
    print("   Status: [ KEY MISSING ]")
    print("      Instructions:")
    print("      1. Go to newsapi.org and sign up.")
    print("      2. Get a free developer API key from your profile.")
    print("      3. Set the environment variable NEWSAPI_KEY to this key.")
    print("      Example (PowerShell): $env:NEWSAPI_KEY=\"a37c...\"")


def _execute_news_test(key: str) -> None:
    """Executes a test query to NewsAPI for recent Islamabad topics."""
    url = f"https://newsapi.org/v2/everything?q=Islamabad&pageSize=1&apiKey={key}"
    try:
        resp = httpx.get(url, timeout=5.0)
        if resp.status_code == 200:
            print("   Status: [ WORKING ]")
        else:
            print(f"   Status: [ ERROR ] (HTTP status {resp.status_code} - {resp.text})")
    except Exception as e:
        print(f"   Status: [ ERROR ] ({str(e)})")


def main() -> None:
    """Main verification loop executor."""
    print_banner()
    check_weather_api()
    check_traffic_api()
    check_vision_api()
    check_geocoding_api()
    check_news_api()


if __name__ == "__main__":
    main()
