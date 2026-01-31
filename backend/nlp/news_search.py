"""
News search module for finding relevant stock news articles.
"""
import requests
from bs4 import BeautifulSoup
import logging
from typing import List, Dict, Optional
import urllib.parse
import time

logger = logging.getLogger(__name__)

def follow_google_news_redirect(url: str) -> str:
    """
    Follow Google News redirect to get the actual article URL.
    """
    try:
        if not url.startswith('https://news.google.com'):
            return url
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        }
        
        response = requests.get(url, headers=headers, timeout=10, allow_redirects=True)
        # The final URL after redirects
        return response.url
    except Exception as e:
        logger.warning(f"Could not follow redirect for {url}: {e}")
        return url

def search_google_news(stock_symbol: str, max_results: int = 5) -> List[Dict[str, str]]:
    """
    Search Google News for articles about a stock symbol.
    Returns a list of dictionaries with 'title', 'url', and 'snippet'.
    """
    try:
        # Google News search URL
        query = f"{stock_symbol} stock news"
        encoded_query = urllib.parse.quote_plus(query)
        url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/rss+xml, application/xml, text/xml, */*',
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'xml')
        items = soup.find_all('item')[:max_results]
        
        articles = []
        for item in items:
            try:
                title = item.find('title')
                link = item.find('link')
                description = item.find('description')
                
                if title and link:
                    # Google News RSS links are redirects, extract actual URL
                    url_text = link.text if hasattr(link, 'text') else str(link)
                    
                    # Handle Google News redirect URLs
                    actual_url = url_text.strip()
                    if 'url?q=' in actual_url:
                        # Extract actual URL from Google redirect
                        try:
                            actual_url = actual_url.split('url?q=')[1].split('&')[0]
                            actual_url = urllib.parse.unquote(actual_url)
                        except:
                            pass
                    elif actual_url.startswith('https://news.google.com'):
                        # Try to follow the redirect to get actual URL
                        actual_url = follow_google_news_redirect(actual_url)
                    
                    # Get snippet/description
                    snippet_text = ''
                    if description:
                        snippet_text = description.text if hasattr(description, 'text') else str(description)
                        # Clean HTML tags from snippet
                        if '<' in snippet_text:
                            from bs4 import BeautifulSoup as BS
                            snippet_text = BS(snippet_text, 'html.parser').get_text()
                    
                    title_text = title.text if hasattr(title, 'text') else str(title)
                    
                    articles.append({
                        'title': title_text,
                        'url': actual_url,
                        'snippet': snippet_text
                    })
            except Exception as e:
                logger.warning(f"Error parsing news item: {e}")
                continue
        
        return articles
    except Exception as e:
        logger.error(f"Error searching Google News: {e}")
        return []

def search_yahoo_finance_news(stock_symbol: str, max_results: int = 5) -> List[Dict[str, str]]:
    """
    Search Yahoo Finance for stock news.
    """
    try:
        url = f"https://finance.yahoo.com/quote/{stock_symbol}/news"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        articles = []
        
        # Find news items (Yahoo Finance structure may vary)
        news_items = soup.find_all(['a', 'div'], class_=lambda x: x and ('news' in x.lower() or 'story' in x.lower()))[:max_results * 2]
        
        for item in news_items[:max_results]:
            try:
                link = item.get('href') if item.name == 'a' else item.find('a')
                if link:
                    if isinstance(link, dict):
                        href = link.get('href', '')
                    else:
                        href = link.get('href', '') if hasattr(link, 'get') else str(link)
                    
                    if href and 'http' in href:
                        title = item.get_text(strip=True)
                        if title and len(title) > 20:
                            articles.append({
                                'title': title,
                                'url': href if href.startswith('http') else f"https://finance.yahoo.com{href}",
                                'snippet': ''
                            })
            except Exception as e:
                logger.warning(f"Error parsing Yahoo Finance item: {e}")
                continue
        
        return articles
    except Exception as e:
        logger.warning(f"Error searching Yahoo Finance: {e}")
        return []

def search_news_articles(stock_symbol: str, max_results: int = 5) -> List[Dict[str, str]]:
    """
    Search for news articles about a stock symbol using multiple sources.
    Returns a list of article dictionaries with 'title', 'url', and 'snippet'.
    """
    articles = []
    
    # Try Google News first
    google_articles = search_google_news(stock_symbol, max_results)
    articles.extend(google_articles)
    
    # If we don't have enough, try Yahoo Finance
    if len(articles) < max_results:
        yahoo_articles = search_yahoo_finance_news(stock_symbol, max_results - len(articles))
        articles.extend(yahoo_articles)
    
    # Remove duplicates based on URL
    seen_urls = set()
    unique_articles = []
    for article in articles:
        url = article.get('url', '')
        if url and url not in seen_urls:
            seen_urls.add(url)
            unique_articles.append(article)
            if len(unique_articles) >= max_results:
                break
    
    return unique_articles[:max_results]

