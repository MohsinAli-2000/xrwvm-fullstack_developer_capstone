import os
from urllib.parse import quote

import requests
from dotenv import load_dotenv

load_dotenv()

backend_url = os.getenv(
    'backend_url', default="http://localhost:3030")
sentiment_analyzer_url = os.getenv(
    'sentiment_analyzer_url',
    default="http://localhost:5050/")

TIMEOUT = 10  # seconds


def get_request(endpoint, **kwargs):
    """GET an endpoint of the dealers and reviews service."""
    try:
        response = requests.get(
            backend_url + endpoint, params=kwargs, timeout=TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as err:
        print(f"GET {endpoint} failed: {err}")
        return None


def analyze_review_sentiments(text):
    """Ask the sentiment service if a text is positive, neutral or negative."""
    # quote() makes spaces and symbols such as "?" and "/" safe in a URL
    request_url = (
        sentiment_analyzer_url.rstrip("/") + "/analyze/" + quote(text, safe="")
    )
    try:
        response = requests.get(request_url, timeout=TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as err:
        print(f"Sentiment analysis failed: {err}")
        return None


def post_review(data_dict):
    """Send a new review to the dealers and reviews service."""
    try:
        response = requests.post(
            backend_url + "/insert_review", json=data_dict, timeout=TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as err:
        print(f"Posting the review failed: {err}")
        return None
