# 📊 Stock News Sentiment Analysis

A full-stack web application that automatically finds and analyzes stock-related news articles using AI-powered natural language processing. The application uses **FinBERT** (a financial domain-specific BERT model) for accurate sentiment analysis and automatically searches for recent news articles about any stock symbol.

## ✨ Features

- 🔍 **Automatic News Search**: Automatically finds recent news articles about any stock symbol
- 📊 **AI-Powered Sentiment Analysis**: Uses FinBERT model for accurate financial sentiment analysis
- 📝 **Article Summarization**: Automatically generates summaries of analyzed articles
- 💾 **History Tracking**: View and track historical sentiment analyses
- 🎨 **Modern UI**: Beautiful, responsive React frontend with real-time updates
- 🔌 **RESTful API**: FastAPI backend with comprehensive endpoints and automatic documentation
- 🚀 **Fast & Reliable**: Optimized for performance with connection pooling and caching

## 🛠️ Tech Stack

### Backend
- **FastAPI**: Modern, fast Python web framework with automatic API documentation
- **SQLAlchemy**: ORM for database operations with connection pooling
- **MySQL**: Relational database for persistent storage
- **Transformers (Hugging Face)**: FinBERT model for financial sentiment analysis
- **Newspaper3k**: Article extraction from URLs
- **BeautifulSoup4**: HTML parsing and content extraction
- **Requests**: HTTP client for web scraping

### Frontend
- **React**: Modern, component-based UI framework
- **Axios**: HTTP client for API communication
- **CSS3**: Modern, responsive styling with animations

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.8+** (Python 3.10+ recommended)
- **Node.js 14+** (Node.js 18+ recommended)
- **npm** (comes with Node.js)
- **MySQL 5.7+** or **MySQL 8.0+**
- **pip** (Python package manager)
- **Git** (for cloning the repository)

### System Requirements

- **RAM**: Minimum 4GB (8GB+ recommended for model loading)
- **Disk Space**: ~2GB for dependencies and models
- **Internet**: Required for initial model download (~500MB)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd stock-news-sentiment
```

### 2. Database Setup

#### Option A: Using MySQL Command Line

```bash
# Login to MySQL
mysql -u root -p

# Create database
CREATE DATABASE stockdb;

# Exit MySQL
exit;
```

#### Option B: Using SQL Script

```bash
# Run the provided SQL script
mysql -u root -p < database_setup.sql
```

#### Configure Database Connection

Edit `backend/database.py` to match your MySQL configuration:

```python
DATABASE_URL = "mysql+pymysql://username:password@localhost/stockdb"
```

Or set it as an environment variable:

```bash
export DATABASE_URL="mysql+pymysql://username:password@localhost/stockdb"
```

### 3. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (if not already created)
python3 -m venv ../venv

# Activate virtual environment
# On macOS/Linux:
source ../venv/bin/activate
# On Windows:
# ..\venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt
```

**Note**: The first time you install dependencies, PyTorch and the FinBERT model will be downloaded. This may take 10-15 minutes depending on your internet connection.

### 4. Frontend Setup

```bash
# Navigate to frontend directory
cd ../frontend/react-app

# Install Node.js dependencies
npm install
```

### 5. Configure Frontend API URL (Optional)

If your backend runs on a different URL, create a `.env` file in `frontend/react-app/`:

```bash
REACT_APP_API_URL=http://localhost:8000
```

## 🏃 Running the Application

### Method 1: Using Shell Scripts (Recommended)

#### Start Backend

```bash
# From project root
chmod +x start_backend.sh
./start_backend.sh
```

Or manually:

```bash
cd backend
source ../venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

#### Start Frontend

```bash
# From project root
chmod +x start_frontend.sh
./start_frontend.sh
```

Or manually:

```bash
cd frontend/react-app
npm start
```

### Method 2: Manual Startup

#### Terminal 1 - Backend Server

```bash
cd backend
source ../venv/bin/activate  # On macOS/Linux
# or
..\venv\Scripts\activate     # On Windows

# Start FastAPI server
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**Expected Output**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Note**: The first startup will take 30-60 seconds as the FinBERT model loads. Subsequent restarts are faster.

#### Terminal 2 - Frontend Server

```bash
cd frontend/react-app
npm start
```

**Expected Output**:
```
Compiled successfully!

You can now view react-app in the browser.

  Local:            http://localhost:3000
  On Your Network:  http://192.168.x.x:3000
```

### 3. Access the Application

- **Frontend**: Open [http://localhost:3000](http://localhost:3000) in your browser
- **Backend API**: [http://localhost:8000](http://localhost:8000)
- **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs) (Interactive Swagger UI)

## 📖 Usage Guide

### Basic Usage

1. **Open the Application**: Navigate to `http://localhost:3000`
2. **Enter Stock Symbol**: Type a stock symbol (e.g., `AAPL`, `TSLA`, `MSFT`, `GOOGL`)
3. **Analyze**: Click "🔍 Analyze Stock News"
4. **View Results**: The application will:
   - Automatically search for recent news articles
   - Extract article content
   - Analyze sentiment using FinBERT
   - Generate a summary
   - Display results with sentiment scores

### Understanding Results

**Sentiment Badge**:
- 🟢 **Bullish**: Positive sentiment (compound score > 0)
- 🔴 **Bearish**: Negative sentiment (compound score < 0)
- ⚪ **Neutral**: Neutral sentiment (compound score ≈ 0)

**Sentiment Scores**:
- **Positive**: Percentage of positive sentiment (0-100%)
- **Neutral**: Percentage of neutral sentiment (0-100%)
- **Negative**: Percentage of negative sentiment (0-100%)

**Summary**: AI-generated summary of the analyzed articles

**Article Information**: Shows how many articles were analyzed and their titles

### Viewing History

Click "Show History" to view recent analyses. You can see:
- Stock symbols analyzed
- Sentiment results
- Summaries
- Timestamps

## 🔌 API Endpoints

### Base URL
```
http://localhost:8000
```

### Endpoints

#### 1. `GET /`
Health check endpoint.

**Response**:
```json
{
  "message": "Stock News Sentiment Analysis API",
  "docs": "/docs"
}
```

#### 2. `POST /api/analyze`
Analyze stock sentiment from news articles.

**Request Body**:
```json
{
  "stock": "AAPL",
  "url": "https://example.com/article"  // Optional - if not provided, searches automatically
}
```

**Response**:
```json
{
  "id": 1,
  "stock": "AAPL",
  "sentiment": "Bullish",
  "positive": 0.7,
  "negative": 0.1,
  "neutral": 0.2,
  "compound": 0.85,
  "summary": "Apple Inc. reported strong quarterly earnings...",
  "articles_analyzed": 3,
  "article_titles": [
    "Apple Reports Record Earnings",
    "AAPL Stock Surges on Strong Results",
    "Analysts Upgrade Apple Price Target"
  ],
  "created_at": "2024-01-15T10:30:00"
}
```

#### 3. `GET /api/results`
Get historical sentiment results.

**Query Parameters**:
- `stock` (optional): Filter by stock symbol (e.g., `?stock=AAPL`)
- `limit` (optional): Maximum number of results (default: 10)

**Example**:
```
GET /api/results?stock=AAPL&limit=5
```

**Response**: Array of sentiment result objects

#### 4. `GET /api/results/{result_id}`
Get a specific sentiment result by ID.

**Response**: Single sentiment result object

#### 5. `GET /docs`
Interactive API documentation (Swagger UI) - **Highly Recommended!**

## 📁 Project Structure

```
stock-news-sentiment/
├── backend/
│   ├── main.py              # FastAPI application entry point
│   ├── database.py          # Database configuration
│   ├── models.py            # SQLAlchemy ORM models
│   ├── requirements.txt     # Python dependencies
│   ├── routes/
│   │   └── stock.py         # API route handlers
│   └── nlp/
│       ├── sentiment.py     # Sentiment analysis module (FinBERT)
│       ├── summarizer.py    # Text summarization module
│       └── news_search.py   # News article search module
├── frontend/
│   └── react-app/
│       ├── src/
│       │   ├── App.js       # Main React component
│       │   ├── App.css      # Component styles
│       │   └── index.js     # React entry point
│       └── package.json     # Node dependencies
├── start_backend.sh         # Backend startup script
├── start_frontend.sh        # Frontend startup script
├── database_setup.sql       # Database setup SQL script
├── README.md                # This file
└── CODE_EXPLAINER.md        # Comprehensive code documentation
```

## 🔧 Configuration

### Environment Variables

#### Backend

Set `DATABASE_URL` to configure database connection:

```bash
export DATABASE_URL="mysql+pymysql://username:password@localhost/stockdb"
```

#### Frontend

Create `frontend/react-app/.env`:

```bash
REACT_APP_API_URL=http://localhost:8000
```

### Database Configuration

Edit `backend/database.py`:

```python
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:password@localhost/stockdb"
)
```

## 🐛 Troubleshooting

### Backend Issues

#### Issue: Backend won't start

**Solution**:
1. Ensure virtual environment is activated
2. Check if port 8000 is already in use: `lsof -i :8000`
3. Verify all dependencies are installed: `pip install -r requirements.txt`
4. Check database connection in `backend/database.py`

#### Issue: Model loading errors

**Solution**:
1. Ensure stable internet connection (first run downloads ~500MB)
2. Check available disk space
3. Verify PyTorch installation: `python -c "import torch; print(torch.__version__)"`
4. Models are cached after first download

#### Issue: Database connection errors

**Solution**:
1. Verify MySQL is running: `mysql -u root -p`
2. Check database exists: `SHOW DATABASES;`
3. Verify credentials in `backend/database.py`
4. Test connection: `mysql -u root -p stockdb`

#### Issue: Article extraction fails

**Solution**:
1. Some websites block automated access
2. Try different stock symbols
3. Check internet connection
4. Verify URL is accessible in browser

### Frontend Issues

#### Issue: Frontend won't start

**Solution**:
1. Ensure Node.js is installed: `node --version`
2. Delete `node_modules` and reinstall: `rm -rf node_modules && npm install`
3. Check if port 3000 is in use: `lsof -i :3000`

#### Issue: API connection errors

**Solution**:
1. Verify backend is running on port 8000
2. Check CORS configuration in `backend/main.py`
3. Verify `REACT_APP_API_URL` in `.env` file
4. Check browser console for detailed errors

#### Issue: CORS errors

**Solution**:
1. Backend is configured to allow all origins (development)
2. In production, update CORS settings in `backend/main.py`
3. Verify backend is running and accessible

### General Issues

#### Issue: Slow performance

**Solution**:
1. First request is slow (model loading)
2. Subsequent requests are faster
3. Consider increasing server resources
4. Check database connection pooling settings

#### Issue: No articles found

**Solution**:
1. Try different stock symbols
2. Check internet connection
3. Verify news sources are accessible
4. Some stock symbols may have limited news coverage

## 📚 Additional Documentation

- **[CODE_EXPLAINER.md](CODE_EXPLAINER.md)**: Comprehensive code documentation and architecture details
- **[DATABASE_SETUP.md](DATABASE_SETUP.md)**: Detailed database setup instructions
- **[QUICKSTART.md](QUICKSTART.md)**: Quick start guide

## 🧪 Testing

### Test Backend API

```bash
# Health check
curl http://localhost:8000/

# Analyze stock
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"stock": "AAPL"}'

# Get results
curl http://localhost:8000/api/results?stock=AAPL&limit=5
```

### Test Frontend

1. Open browser developer tools (F12)
2. Check Console for errors
3. Check Network tab for API calls
4. Verify API responses

## 🚀 Deployment

### Production Considerations

1. **Environment Variables**: Use environment variables for sensitive data
2. **CORS**: Restrict CORS to specific origins
3. **HTTPS**: Use HTTPS in production
4. **Rate Limiting**: Implement API rate limiting
5. **Authentication**: Add API authentication
6. **Database**: Use production-grade database configuration
7. **Logging**: Configure proper logging
8. **Monitoring**: Set up application monitoring

### Deployment Options

- **Backend**: Deploy to AWS, Heroku, DigitalOcean, or similar
- **Frontend**: Deploy to Netlify, Vercel, or AWS S3 + CloudFront
- **Database**: Use managed MySQL service (AWS RDS, Google Cloud SQL)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is for educational purposes.

## 🙏 Acknowledgments

- **FinBERT**: [ProsusAI/finbert](https://huggingface.co/ProsusAI/finbert) - Financial sentiment analysis model
- **FastAPI**: Modern Python web framework
- **React**: UI framework
- **Transformers**: Hugging Face library for NLP models

## 📞 Support

If you encounter any issues:

1. Check the [Troubleshooting](#-troubleshooting) section
2. Review the [CODE_EXPLAINER.md](CODE_EXPLAINER.md) for detailed documentation
3. Check existing GitHub issues
4. Create a new issue with detailed error information

## 🎯 Future Enhancements

- [ ] BART model integration for advanced summarization
- [ ] Real-time sentiment tracking with WebSockets
- [ ] Sentiment trend charts and analytics
- [ ] Multi-language support
- [ ] User accounts and personalized history
- [ ] Email alerts for significant sentiment changes
- [ ] Mobile app version
- [ ] Advanced filtering and search options

---

**Made with ❤️ for financial sentiment analysis**
