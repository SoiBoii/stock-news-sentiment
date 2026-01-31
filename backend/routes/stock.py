from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from newspaper import Article
from database import SessionLocal
from models import SentimentResult
from nlp.sentiment import analyze_sentiment
from nlp.summarizer import summarize
from nlp.news_search import search_news_articles
from typing import List, Optional, Dict, Any
from sqlalchemy import desc
import requests
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class StockRequest(BaseModel):
    stock: str
    url: Optional[str] = None  # URL is now optional

def extract_article_text(url: str) -> str:
    """
    Extract article text from URL with multiple fallback methods.
    """
    # Method 1: Try newspaper3k with proper headers
    try:
        article = Article(url, language='en')
        # Set user agent to avoid blocking
        article.config.browser_user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        article.config.request_timeout = 10
        article.download()
        article.parse()
        
        if article.text and len(article.text.strip()) > 100:
            return article.text
    except Exception as e:
        logger.warning(f"Newspaper3k failed: {str(e)}")
    
    # Method 2: Fallback to requests + BeautifulSoup
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "header", "footer", "aside"]):
            script.decompose()
        
        # Try to find article content
        # Common article selectors
        article_selectors = [
            'article',
            '[role="article"]',
            '.article-content',
            '.article-body',
            '.post-content',
            '.entry-content',
            'main',
            '.content',
        ]
        
        text = ""
        for selector in article_selectors:
            article_elem = soup.select_one(selector)
            if article_elem:
                text = article_elem.get_text(separator=' ', strip=True)
                if len(text) > 200:  # Ensure we got substantial content
                    break
        
        # If no article element found, get all paragraphs
        if len(text) < 200:
            paragraphs = soup.find_all('p')
            text = ' '.join([p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 50])
        
        if text and len(text.strip()) > 100:
            return text.strip()
            
    except Exception as e:
        logger.warning(f"Requests fallback failed: {str(e)}")
    
    raise HTTPException(
        status_code=400, 
        detail="Could not extract article text. The website may be blocking automated access or the URL may not be accessible. Try a different news source or check if the URL is correct."
    )

def analyze_multiple_articles(articles: List[Dict[str, str]], stock_symbol: str) -> Dict[str, Any]:
    """
    Analyze multiple articles and return aggregated sentiment.
    Uses article snippets as fallback if full extraction fails.
    """
    all_texts = []
    successful_articles = []
    failed_count = 0
    using_snippets = False
    
    for article in articles:
        try:
            url = article.get('url', '')
            title = article.get('title', '')
            snippet = article.get('snippet', '')
            
            if not url:
                failed_count += 1
                continue
            
            text = None
            # Try to extract full article text
            try:
                logger.info(f"Attempting to extract article from: {url[:80]}...")
                text = extract_article_text(url)
                if text and len(text.strip()) > 100:
                    all_texts.append(text)
                    successful_articles.append({
                        'url': url,
                        'title': title,
                        'text': text
                    })
                    logger.info(f"Successfully extracted article: {title[:50]}")
                    continue
            except HTTPException as he:
                # If it's an HTTP exception from extract_article_text, log and try fallback
                logger.warning(f"HTTP error extracting article from {url[:80]}: {str(he)}")
                # Don't re-raise, try snippet fallback instead
            except Exception as e:
                logger.warning(f"Failed to extract article from {url[:80]}: {str(e)}")
                # Continue to try snippet fallback
            
            # Fallback: Use title + snippet if available
            if snippet and len(snippet.strip()) > 50:
                combined_text = f"{title}. {snippet}"
                if len(combined_text.strip()) > 50:
                    all_texts.append(combined_text)
                    successful_articles.append({
                        'url': url,
                        'title': title,
                        'text': combined_text
                    })
                    using_snippets = True
                    logger.info(f"Using snippet for article: {title[:50]}")
                    continue
            
            # Last resort: Use just the title if it's descriptive enough
            if title and len(title.strip()) > 30:
                all_texts.append(title)
                successful_articles.append({
                    'url': url,
                    'title': title,
                    'text': title
                })
                using_snippets = True
                logger.info(f"Using title only for article: {title[:50]}")
            else:
                failed_count += 1
                
        except HTTPException:
            # Re-raise HTTP exceptions
            raise
        except Exception as e:
            failed_count += 1
            logger.warning(f"Error processing article: {str(e)}")
            continue
    
    if not all_texts:
        error_msg = f"Could not extract text from any of the {len(articles)} articles found. "
        if failed_count > 0:
            error_msg += f"({failed_count} articles failed to extract). "
        error_msg += "The websites may be blocking automated access. Please try again or use a different stock symbol."
        raise HTTPException(status_code=400, detail=error_msg)
    
    logger.info(f"Successfully processed {len(all_texts)} out of {len(articles)} articles" + 
                (" (using snippets/titles)" if using_snippets else " (full text)"))
    
    # Combine all article texts
    combined_text = "\n\n".join(all_texts)
    
    # Analyze combined sentiment
    pos, neg, neu, comp = analyze_sentiment(combined_text)
    
    # Create summary from combined text
    summary = summarize(combined_text)
    
    # Determine overall sentiment
    sentiment = "Bullish" if comp > 0 else "Bearish" if comp < 0 else "Neutral"
    
    return {
        'sentiment': sentiment,
        'positive': pos,
        'negative': neg,
        'neutral': neu,
        'compound': comp,
        'summary': summary,
        'articles_analyzed': len(successful_articles),
        'article_titles': [a['title'] for a in successful_articles[:3]]  # Top 3 titles
    }

@router.post("/analyze")
def analyze_stock(data: StockRequest):
    try:
        stock_symbol = data.stock.upper()
        
        # If URL is provided, use it; otherwise search for news
        if data.url:
            # Single article analysis (original behavior)
            text = extract_article_text(data.url)
            pos, neg, neu, comp = analyze_sentiment(text)
            summary = summarize(text)
            sentiment = "Bullish" if comp > 0 else "Bearish" if comp < 0 else "Neutral"
            articles_analyzed = 1
            article_titles = []
        else:
            # Automatic news search and analysis
            logger.info(f"Searching for news about {stock_symbol}")
            try:
                articles = search_news_articles(stock_symbol, max_results=5)
            except Exception as e:
                logger.error(f"Error searching for news: {e}", exc_info=True)
                raise HTTPException(
                    status_code=500,
                    detail=f"Error searching for news articles: {str(e)}. Please try again."
                )
            
            if not articles:
                raise HTTPException(
                    status_code=404,
                    detail=f"Could not find any news articles for {stock_symbol}. Please try a different stock symbol or provide a specific article URL."
                )
            
            logger.info(f"Found {len(articles)} articles, analyzing...")
            try:
                analysis_result = analyze_multiple_articles(articles, stock_symbol)
                pos = analysis_result['positive']
                neg = analysis_result['negative']
                neu = analysis_result['neutral']
                comp = analysis_result['compound']
                sentiment = analysis_result['sentiment']
                summary = analysis_result['summary']
                articles_analyzed = analysis_result['articles_analyzed']
                article_titles = analysis_result['article_titles']
            except HTTPException:
                # Re-raise HTTP exceptions from analyze_multiple_articles
                raise
            except Exception as e:
                logger.error(f"Error analyzing articles: {e}", exc_info=True)
                raise HTTPException(
                    status_code=500,
                    detail=f"Error analyzing articles: {str(e)}. Please try again."
                )

        # Save to database
        db = SessionLocal()
        try:
            record = SentimentResult(
                stock=stock_symbol,
                positive=pos,
                negative=neg,
                neutral=neu,
                compound=comp,
                sentiment=sentiment,
                summary=summary
            )
            db.add(record)
            db.commit()
            db.refresh(record)
            
            result = {
                "id": record.id,
                "stock": record.stock,
                "sentiment": sentiment,
                "positive": pos,
                "negative": neg,
                "neutral": neu,
                "compound": comp,
                "summary": summary,
                "articles_analyzed": articles_analyzed,
                "article_titles": article_titles,
                "created_at": record.created_at.isoformat() if record.created_at else None
            }
            return result
        finally:
            db.close()
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error analyzing stock: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error analyzing stock: {str(e)}")

@router.get("/results")
def get_results(stock: Optional[str] = None, limit: int = 10):
    db = SessionLocal()
    try:
        query = db.query(SentimentResult)
        if stock:
            query = query.filter(SentimentResult.stock == stock.upper())
        results = query.order_by(desc(SentimentResult.created_at)).limit(limit).all()
        
        return [
            {
                "id": r.id,
                "stock": r.stock,
                "sentiment": r.sentiment,
                "positive": r.positive,
                "negative": r.negative,
                "neutral": r.neutral,
                "compound": r.compound,
                "summary": r.summary,
                "created_at": r.created_at.isoformat() if r.created_at else None
            }
            for r in results
        ]
    finally:
        db.close()

@router.get("/results/{result_id}")
def get_result(result_id: int):
    db = SessionLocal()
    try:
        result = db.query(SentimentResult).filter(SentimentResult.id == result_id).first()
        if not result:
            raise HTTPException(status_code=404, detail="Result not found")
        
        return {
            "id": result.id,
            "stock": result.stock,
            "sentiment": result.sentiment,
            "positive": result.positive,
            "negative": result.negative,
            "neutral": result.neutral,
            "compound": result.compound,
            "summary": result.summary,
            "created_at": result.created_at.isoformat() if result.created_at else None
        }
    finally:
        db.close()
