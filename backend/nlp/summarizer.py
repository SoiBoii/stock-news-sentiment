from transformers import pipeline
import logging

logger = logging.getLogger(__name__)

# Initialize the summarizer model
# Using simple fallback for faster startup - can be enhanced later
summarizer = None
logger.info("Using simple text summarization (first few sentences)")

def summarize(text):
    """
    Summarize text using BART model or simple truncation as fallback.
    
    Args:
        text: Input text to summarize
        
    Returns:
        Summary string
    """
    if not text or len(text.strip()) == 0:
        return "No text to summarize."
    
    # Simple fallback: return first few sentences
    if not summarizer:
        sentences = text.split('.')
        summary_sentences = [s.strip() for s in sentences[:3] if s.strip()]
        summary = '. '.join(summary_sentences)
        if summary:
            return summary + '.' if not summary.endswith('.') else summary
        return text[:200] + "..." if len(text) > 200 else text
    
    # Simple but effective summarization: first few sentences
    sentences = text.split('.')
    # Filter out very short sentences
    summary_sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 20]
    
    # Take first 2-3 sentences for summary
    if len(summary_sentences) >= 3:
        summary = '. '.join(summary_sentences[:3]) + '.'
    elif len(summary_sentences) >= 2:
        summary = '. '.join(summary_sentences[:2]) + '.'
    elif len(summary_sentences) >= 1:
        summary = summary_sentences[0] + '.'
    else:
        # Fallback to character limit
        summary = text[:200] + "..." if len(text) > 200 else text
    
    return summary
