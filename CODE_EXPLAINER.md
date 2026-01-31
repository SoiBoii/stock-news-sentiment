# Stock News Sentiment Analysis - Code Explanation

This document provides a comprehensive explanation of the codebase structure, architecture, and implementation details of the Stock News Sentiment Analysis application.

## Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Backend Structure](#backend-structure)
4. [Frontend Structure](#frontend-structure)
5. [Key Components Explained](#key-components-explained)
6. [Data Flow](#data-flow)
7. [API Endpoints](#api-endpoints)
8. [Database Schema](#database-schema)
9. [NLP Models](#nlp-models)
10. [Error Handling](#error-handling)

---

## Project Overview

This is a full-stack web application that automatically finds and analyzes stock-related news articles using AI-powered natural language processing. The application:

- **Automatically searches** for recent news articles about a given stock symbol
- **Extracts article content** from various news sources
- **Analyzes sentiment** using FinBERT (a financial domain-specific BERT model)
- **Generates summaries** of the analyzed articles
- **Stores results** in a MySQL database for historical tracking

---

## Architecture

The application follows a **client-server architecture** with clear separation of concerns:

```
┌─────────────────┐         HTTP/REST API         ┌─────────────────┐
│                 │ ◄──────────────────────────► │                 │
│  React Frontend │                               │  FastAPI Backend │
│  (Port 3000)    │                               │  (Port 8000)     │
│                 │                               │                 │
└─────────────────┘                               └─────────────────┘
                                                           │
                                                           │ SQLAlchemy ORM
                                                           ▼
                                                  ┌─────────────────┐
                                                  │   MySQL Database│
                                                  │   (stockdb)     │
                                                  └─────────────────┘
```

### Technology Stack

**Backend:**
- **FastAPI**: Modern, fast Python web framework with automatic API documentation
- **SQLAlchemy**: ORM for database operations
- **MySQL**: Relational database for persistent storage
- **Transformers (Hugging Face)**: Pre-trained NLP models (FinBERT)
- **Newspaper3k**: Article extraction from URLs
- **BeautifulSoup4**: HTML parsing and content extraction
- **Requests**: HTTP client for web scraping

**Frontend:**
- **React**: Component-based UI framework
- **Axios**: HTTP client for API communication
- **CSS3**: Modern, responsive styling

---

## Backend Structure

```
backend/
├── main.py                 # FastAPI application entry point
├── database.py             # Database configuration and connection
├── models.py               # SQLAlchemy ORM models
├── requirements.txt        # Python dependencies
├── routes/
│   └── stock.py            # API route handlers
└── nlp/
    ├── sentiment.py        # Sentiment analysis module
    ├── summarizer.py       # Text summarization module
    └── news_search.py      # News article search module
```

### 1. `main.py` - Application Entry Point

**Purpose**: Initializes the FastAPI application and configures middleware.

**Key Components**:
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Stock News Sentiment Analysis API", version="1.0.0")
```

**CORS Configuration**: Allows cross-origin requests from the React frontend:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Database Initialization**: Creates database tables on startup:
```python
Base.metadata.create_all(bind=engine)
```

**Router Registration**: Includes the stock analysis routes:
```python
app.include_router(router, prefix="/api", tags=["stock"])
```

---

### 2. `database.py` - Database Configuration

**Purpose**: Configures the database connection using SQLAlchemy.

**Key Features**:
- **Environment Variable Support**: Can use `DATABASE_URL` environment variable
- **Connection Pooling**: Optimized for performance with `pool_pre_ping` and `pool_recycle`
- **Session Management**: Provides `SessionLocal` for database operations

**Connection String Format**:
```
mysql+pymysql://username:password@host:port/database_name
```

**Connection Pool Settings**:
- `pool_pre_ping=True`: Verifies connections before using them (prevents stale connections)
- `pool_recycle=3600`: Recycles connections after 1 hour (prevents timeout issues)

---

### 3. `models.py` - Database Models

**Purpose**: Defines the SQLAlchemy ORM model for sentiment analysis results.

**SentimentResult Model**:
```python
class SentimentResult(Base):
    __tablename__ = "sentiment_results"
    
    id = Column(Integer, primary_key=True, index=True)
    stock = Column(String(20))              # Stock symbol (e.g., "AAPL")
    positive = Column(Float)                # Positive sentiment score (0-1)
    negative = Column(Float)               # Negative sentiment score (0-1)
    neutral = Column(Float)                 # Neutral sentiment score (0-1)
    compound = Column(Float)                # Compound sentiment score (-1 to 1)
    sentiment = Column(String(20))          # Overall sentiment ("Bullish"/"Bearish"/"Neutral")
    summary = Column(Text)                  # Article summary text
    created_at = Column(DateTime(timezone=True), server_default=func.now())
```

**Key Points**:
- `created_at` is automatically set using `func.now()` (server-side timestamp)
- `id` is auto-incremented primary key
- `summary` uses `Text` type for long-form content

---

### 4. `routes/stock.py` - API Route Handlers

**Purpose**: Contains all API endpoint handlers for stock sentiment analysis.

#### 4.1 `extract_article_text(url: str) -> str`

**Purpose**: Extracts article text from a URL using multiple fallback methods.

**Implementation Strategy**:
1. **Primary Method**: Uses `newspaper3k` library with proper user-agent headers
2. **Fallback Method**: Uses `requests` + `BeautifulSoup` with multiple HTML selectors
3. **Error Handling**: Raises `HTTPException` if both methods fail

**Key Features**:
- Sets browser-like user-agent to avoid blocking
- Tries multiple CSS selectors for article content
- Removes non-content elements (scripts, styles, nav, etc.)
- Validates extracted text length (>100 characters)

**Selectors Tried** (in order):
- `article`
- `[role="article"]`
- `.article-content`
- `.article-body`
- `.post-content`
- `.entry-content`
- `main`
- `.content`
- All `<p>` tags (if selectors fail)

#### 4.2 `analyze_multiple_articles(articles, stock_symbol) -> Dict`

**Purpose**: Analyzes multiple articles and aggregates sentiment scores.

**Process Flow**:
1. **Article Extraction**: Attempts to extract full text from each article
2. **Fallback Strategy**: If extraction fails:
   - Uses title + snippet if available
   - Uses title only if snippet unavailable
   - Skips article if all methods fail
3. **Text Aggregation**: Combines all successful article texts
4. **Sentiment Analysis**: Analyzes combined text using FinBERT
5. **Summarization**: Generates summary from combined text
6. **Result Compilation**: Returns aggregated scores and metadata

**Return Structure**:
```python
{
    'sentiment': 'Bullish' | 'Bearish' | 'Neutral',
    'positive': float,      # 0-1
    'negative': float,      # 0-1
    'neutral': float,       # 0-1
    'compound': float,      # -1 to 1
    'summary': str,
    'articles_analyzed': int,
    'article_titles': List[str]  # Top 3 titles
}
```

#### 4.3 `POST /api/analyze` - Main Analysis Endpoint

**Purpose**: Analyzes stock sentiment from news articles.

**Request Body**:
```json
{
  "stock": "AAPL",
  "url": "https://example.com/article"  // Optional
}
```

**Process Flow**:
1. **Input Validation**: Converts stock symbol to uppercase
2. **Article Source Decision**:
   - If `url` provided: Analyze single article
   - If `url` not provided: Search for news articles automatically
3. **News Search** (if no URL):
   - Calls `search_news_articles()` to find articles
   - Handles search errors gracefully
4. **Analysis**:
   - Single article: Direct analysis
   - Multiple articles: Calls `analyze_multiple_articles()`
5. **Database Storage**: Saves results to MySQL
6. **Response**: Returns analysis results with metadata

**Response Structure**:
```json
{
  "id": 1,
  "stock": "AAPL",
  "sentiment": "Bullish",
  "positive": 0.7,
  "negative": 0.1,
  "neutral": 0.2,
  "compound": 0.85,
  "summary": "Article summary...",
  "articles_analyzed": 3,
  "article_titles": ["Title 1", "Title 2", "Title 3"],
  "created_at": "2024-01-01T12:00:00"
}
```

**Error Handling**:
- `400 Bad Request`: Article extraction failed
- `404 Not Found`: No articles found for stock symbol
- `500 Internal Server Error`: Unexpected errors during processing

#### 4.4 `GET /api/results` - Get Historical Results

**Purpose**: Retrieves historical sentiment analysis results.

**Query Parameters**:
- `stock` (optional): Filter by stock symbol
- `limit` (optional, default: 10): Maximum number of results

**Example**:
```
GET /api/results?stock=AAPL&limit=5
```

**Response**: Array of sentiment result objects (same structure as analyze endpoint)

#### 4.5 `GET /api/results/{result_id}` - Get Specific Result

**Purpose**: Retrieves a specific sentiment analysis result by ID.

**Error Handling**:
- `404 Not Found`: Result ID doesn't exist

---

### 5. `nlp/sentiment.py` - Sentiment Analysis Module

**Purpose**: Provides sentiment analysis using FinBERT model.

**FinBERT Model**:
- **Model**: `ProsusAI/finbert`
- **Type**: Financial domain-specific BERT model
- **Task**: Sentiment classification (positive/negative/neutral)
- **Input**: Financial text (truncated to 512 tokens)
- **Output**: Label and confidence score

**Function: `analyze_sentiment(text: str) -> Tuple[float, float, float, float]`**

**Returns**: `(positive, negative, neutral, compound)`

**Process**:
1. **Model Loading**: Loads FinBERT on module import (cached after first load)
2. **Text Preprocessing**: Truncates to 512 characters (model limit)
3. **Sentiment Classification**: Runs text through FinBERT pipeline
4. **Score Mapping**: Converts model output to normalized scores:
   - **Positive**: `(0.7, 0.1, 0.2, score)` if label contains "positive"
   - **Negative**: `(0.1, 0.7, 0.2, -score)` if label contains "negative"
   - **Neutral**: `(0.2, 0.2, 0.6, 0.0)` otherwise
5. **Error Handling**: Returns neutral scores on error

**Key Points**:
- Model is loaded once at startup (not per request)
- First request may be slow due to model download
- Subsequent requests are fast (model cached in memory)

---

### 6. `nlp/summarizer.py` - Text Summarization Module

**Purpose**: Generates summaries of article text.

**Current Implementation**: Simple sentence-based summarization (fast and reliable)

**Function: `summarize(text: str) -> str`**

**Process**:
1. **Text Validation**: Checks if text is non-empty
2. **Sentence Extraction**: Splits text by periods
3. **Sentence Filtering**: Removes very short sentences (<20 characters)
4. **Summary Generation**: Takes first 2-3 meaningful sentences
5. **Formatting**: Ensures proper punctuation

**Fallback Strategy**:
- If no sentences found: Returns first 200 characters with "..."
- If text too short: Returns as-is

**Future Enhancement**: Can be upgraded to use BART model for more sophisticated summarization (currently disabled for faster startup).

---

### 7. `nlp/news_search.py` - News Search Module

**Purpose**: Automatically finds news articles about a stock symbol.

#### 7.1 `search_google_news(stock_symbol, max_results) -> List[Dict]`

**Purpose**: Searches Google News RSS feed for articles.

**Process**:
1. **Query Construction**: Creates search query: `"{stock_symbol} stock news"`
2. **RSS Feed Access**: Fetches Google News RSS feed
3. **XML Parsing**: Parses RSS XML using BeautifulSoup
4. **URL Extraction**: Extracts and resolves Google News redirect URLs
5. **Article Metadata**: Extracts title, URL, and snippet/description

**Google News RSS URL Format**:
```
https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en
```

**URL Redirect Handling**:
- Google News RSS links are redirects
- `follow_google_news_redirect()` resolves actual article URLs
- Handles both `url?q=` format and direct redirects

#### 7.2 `search_yahoo_finance_news(stock_symbol, max_results) -> List[Dict]`

**Purpose**: Searches Yahoo Finance for stock news.

**Process**:
1. **Page Access**: Fetches Yahoo Finance news page for stock
2. **HTML Parsing**: Parses HTML to find news links
3. **Link Extraction**: Finds news article links
4. **Metadata Extraction**: Extracts titles and URLs

**Yahoo Finance URL Format**:
```
https://finance.yahoo.com/quote/{stock_symbol}/news
```

#### 7.3 `search_news_articles(stock_symbol, max_results) -> List[Dict]`

**Purpose**: Main function that combines multiple news sources.

**Process**:
1. **Primary Source**: Searches Google News first
2. **Secondary Source**: If not enough results, searches Yahoo Finance
3. **Deduplication**: Removes duplicate articles based on URL
4. **Result Limiting**: Returns up to `max_results` articles

**Return Format**:
```python
[
    {
        'title': 'Article Title',
        'url': 'https://example.com/article',
        'snippet': 'Article snippet/description'
    },
    ...
]
```

---

## Frontend Structure

```
frontend/react-app/
├── src/
│   ├── App.js          # Main React component
│   ├── App.css         # Component styles
│   ├── index.js        # React entry point
│   └── index.css       # Global styles
└── package.json        # Node dependencies
```

### `App.js` - Main React Component

**Purpose**: Main UI component for the application.

**State Management**:
```javascript
const [stock, setStock] = useState('');           // Stock symbol input
const [loading, setLoading] = useState(false);    // Loading state
const [result, setResult] = useState(null);       // Analysis result
const [error, setError] = useState(null);         // Error message
const [history, setHistory] = useState([]);       // Historical results
const [showHistory, setShowHistory] = useState(false); // History visibility
```

**Key Functions**:

1. **`fetchHistory()`**: Fetches historical analysis results on component mount
2. **`handleSubmit(e)`**: Handles form submission for stock analysis
   - Validates input
   - Calls `/api/analyze` endpoint
   - Updates UI with results
   - Refreshes history
3. **`getSentimentColor(sentiment)`**: Returns color code for sentiment badge
4. **`getSentimentEmoji(sentiment)`**: Returns emoji for sentiment

**UI Components**:
- **Form Section**: Stock symbol input and submit button
- **Result Card**: Displays sentiment analysis results with:
  - Sentiment badge (Bullish/Bearish/Neutral)
  - Sentiment score bars (positive/negative/neutral)
  - Article titles (if multiple articles analyzed)
  - Summary text
  - Timestamp
- **History Section**: Toggleable list of recent analyses

**API Integration**:
- Uses `axios` for HTTP requests
- Base URL: `process.env.REACT_APP_API_URL || 'http://localhost:8000'`
- Error handling: Displays user-friendly error messages

---

## Data Flow

### Complete Request Flow

```
1. User enters stock symbol in React frontend
   ↓
2. Frontend sends POST request to /api/analyze
   {
     "stock": "AAPL"
   }
   ↓
3. Backend receives request in routes/stock.py
   ↓
4. Backend calls search_news_articles("AAPL")
   ↓
5. News search module:
   - Searches Google News RSS
   - Searches Yahoo Finance (if needed)
   - Returns list of articles
   ↓
6. Backend calls analyze_multiple_articles()
   - Extracts text from each article
   - Falls back to snippets/titles if needed
   - Combines all texts
   ↓
7. Backend calls analyze_sentiment(combined_text)
   - FinBERT model analyzes text
   - Returns sentiment scores
   ↓
8. Backend calls summarize(combined_text)
   - Generates summary from text
   ↓
9. Backend saves result to database
   - Creates SentimentResult record
   - Commits to MySQL
   ↓
10. Backend returns JSON response
    {
      "id": 1,
      "stock": "AAPL",
      "sentiment": "Bullish",
      ...
    }
    ↓
11. Frontend receives response
    - Updates result state
    - Displays sentiment analysis
    - Refreshes history
```

---

## API Endpoints

### Base URL
```
http://localhost:8000
```

### Endpoints

#### 1. `GET /`
**Purpose**: API health check

**Response**:
```json
{
  "message": "Stock News Sentiment Analysis API",
  "docs": "/docs"
}
```

#### 2. `POST /api/analyze`
**Purpose**: Analyze stock sentiment from news articles

**Request Body**:
```json
{
  "stock": "AAPL",
  "url": "https://example.com/article"  // Optional
}
```

**Response**: See [Response Structure](#43-post-apianalyze---main-analysis-endpoint)

#### 3. `GET /api/results`
**Purpose**: Get historical sentiment results

**Query Parameters**:
- `stock` (optional): Filter by stock symbol
- `limit` (optional, default: 10): Maximum results

**Response**: Array of sentiment result objects

#### 4. `GET /api/results/{result_id}`
**Purpose**: Get specific result by ID

**Response**: Single sentiment result object

#### 5. `GET /docs`
**Purpose**: Interactive API documentation (Swagger UI)

---

## Database Schema

### Table: `sentiment_results`

| Column      | Type         | Constraints | Description                    |
|-------------|--------------|-------------|--------------------------------|
| id          | INTEGER      | PRIMARY KEY | Auto-increment ID              |
| stock       | VARCHAR(20)  |             | Stock symbol                   |
| positive    | FLOAT        |             | Positive sentiment score (0-1)  |
| negative    | FLOAT        |             | Negative sentiment score (0-1) |
| neutral     | FLOAT        |             | Neutral sentiment score (0-1)  |
| compound    | FLOAT        |             | Compound score (-1 to 1)       |
| sentiment   | VARCHAR(20)  |             | Overall sentiment label        |
| summary     | TEXT         |             | Article summary                |
| created_at  | DATETIME     |             | Timestamp (auto-set)           |

**Indexes**:
- Primary key on `id`
- Index on `id` (for fast lookups)

---

## NLP Models

### FinBERT (Financial BERT)

**Model**: `ProsusAI/finbert`

**Purpose**: Financial domain-specific sentiment analysis

**Characteristics**:
- Pre-trained on financial news and reports
- Better accuracy for financial text than general BERT
- Outputs: positive/negative/neutral labels with confidence scores

**Usage**:
- Loaded once at application startup
- Cached in memory for fast inference
- First load downloads model (~500MB)

**Input/Output**:
- **Input**: Financial text (max 512 tokens)
- **Output**: `{"label": "positive/negative/neutral", "score": 0.0-1.0}`

---

## Error Handling

### Backend Error Handling Strategy

1. **HTTP Exceptions**: User-facing errors return appropriate HTTP status codes
   - `400 Bad Request`: Invalid input or extraction failure
   - `404 Not Found`: Resource not found
   - `500 Internal Server Error`: Unexpected server errors

2. **Logging**: All errors are logged with context
   ```python
   logger.error(f"Error analyzing stock: {str(e)}", exc_info=True)
   ```

3. **Graceful Degradation**:
   - Article extraction: Multiple fallback methods
   - Sentiment analysis: Returns neutral on error
   - News search: Returns empty list on failure (handled gracefully)

4. **Database Error Handling**:
   - Uses try/finally blocks to ensure connections are closed
   - Transactions are committed only on success

### Frontend Error Handling

1. **API Errors**: Displays user-friendly error messages
   ```javascript
   setError(err.response?.data?.detail || 'Failed to analyze stock news. Please try again.');
   ```

2. **Network Errors**: Handled by axios with fallback messages

3. **Validation**: Client-side validation before API calls

---

## Performance Considerations

### Backend Optimization

1. **Model Loading**: FinBERT loaded once at startup (not per request)
2. **Connection Pooling**: Database connections are pooled and reused
3. **Text Truncation**: Long texts are truncated to model limits
4. **Async Operations**: FastAPI handles requests asynchronously

### Frontend Optimization

1. **State Management**: Efficient React state updates
2. **Conditional Rendering**: Only renders components when needed
3. **API Caching**: History is fetched once and refreshed after new analysis

---

## Security Considerations

### Current Implementation

1. **CORS**: Configured to allow all origins (should be restricted in production)
2. **Input Validation**: Stock symbols are validated and sanitized
3. **SQL Injection**: Protected by SQLAlchemy ORM
4. **XSS**: React automatically escapes user input

### Production Recommendations

1. **CORS**: Specify exact frontend origin
2. **Rate Limiting**: Implement request rate limiting
3. **Authentication**: Add API key or JWT authentication
4. **HTTPS**: Use HTTPS in production
5. **Input Sanitization**: Additional validation for stock symbols

---

## Future Enhancements

1. **BART Summarization**: Re-enable BART model for better summaries
2. **Caching**: Cache news search results to reduce API calls
3. **Real-time Updates**: WebSocket support for real-time sentiment tracking
4. **Multi-language Support**: Support for non-English news articles
5. **Sentiment Trends**: Track sentiment over time with charts
6. **User Accounts**: User-specific analysis history
7. **Email Alerts**: Notify users of significant sentiment changes

---

## Conclusion

This codebase demonstrates a production-ready full-stack application with:
- Clean architecture and separation of concerns
- Robust error handling and fallback strategies
- Modern web technologies (FastAPI, React)
- AI/ML integration (FinBERT)
- Comprehensive documentation

The modular design makes it easy to extend and maintain, while the use of pre-trained models ensures good performance without requiring extensive ML expertise.

