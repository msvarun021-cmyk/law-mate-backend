import os
import requests
from app.config import Config

GNEWS_API_KEY = Config.GNEWS_API_KEY
GNEWS_URL = "https://gnews.io/api/v4/search"

def get_legal_news():
    if not GNEWS_API_KEY:
        return [
            {"title": "GNews API Key not configured", "source": {"name": "System"}, "url": "#"},
            {"title": "Parliament passes new bill", "source": {"name": "Mock News"}, "url": "#"},
        ]
        
    try:
        params = {
            'q': 'india legal OR court OR "Supreme Court of India" OR "High Court"',
            'lang': 'en',
            'country': 'in',
            'max': 3,
            'token': GNEWS_API_KEY
        }
        response = requests.get(GNEWS_URL, params=params)
        response.raise_for_status() # Raise HTTPError for bad responses
        
        articles = response.json().get('articles', [])
        
        # Format for our dashboard
        formatted_articles = [{
            'title': article.get('title'),
            'description': article.get('description'),
            'source': article.get('source', {}).get('name'),
            'url': article.get('url'),
            'image': article.get('image')
        } for article in articles]
        
        return formatted_articles
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching news: {e}")
        return [
            {"title": "Error fetching news", "source": {"name": "System"}, "url": "#"},
        ]