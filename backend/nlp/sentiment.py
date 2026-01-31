from transformers import pipeline
import logging

logger = logging.getLogger(__name__)

# Initialize the sentiment model
try:
    sentiment_model = pipeline(
        "sentiment-analysis",
        model="ProsusAI/finbert"
    )
    logger.info("Sentiment model loaded successfully")
except Exception as e:
    logger.error(f"Error loading sentiment model: {e}")
    sentiment_model = None

def analyze_sentiment(text):
    """
    Analyze sentiment of financial text using FinBERT model.
    
    Args:
        text: Input text to analyze
        
    Returns:
        Tuple of (positive, negative, neutral, compound) scores
    """
    if not sentiment_model:
        raise RuntimeError("Sentiment model not loaded")
    
    if not text or len(text.strip()) == 0:
        return 0.2, 0.2, 0.6, 0.0
    
    try:
        # Truncate to model's max length
        text_to_analyze = text[:512] if len(text) > 512 else text
        result = sentiment_model(text_to_analyze)
        
        if not result or len(result) == 0:
            return 0.2, 0.2, 0.6, 0.0
        
        label = result[0]["label"].lower()
        score = result[0]["score"]
        
        if "positive" in label:
            return 0.7, 0.1, 0.2, score
        elif "negative" in label:
            return 0.1, 0.7, 0.2, -score
        else:
            return 0.2, 0.2, 0.6, 0.0
    except Exception as e:
        logger.error(f"Error analyzing sentiment: {e}")
        # Return neutral sentiment on error
        return 0.2, 0.2, 0.6, 0.0
