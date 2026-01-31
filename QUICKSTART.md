# Quick Start Guide

## Prerequisites Check

1. **MySQL Database**: Make sure MySQL is running and create the database:
   ```sql
   CREATE DATABASE stockdb;
   ```

2. **Update Database Credentials** (if needed):
   Edit `backend/database.py` and update the connection string:
   ```python
   DATABASE_URL = "mysql+pymysql://YOUR_USER:YOUR_PASSWORD@localhost/stockdb"
   ```

## Step 1: Install Frontend Dependencies

```bash
cd frontend/react-app
npm install
```

This will install axios and all other dependencies.

## Step 2: Start Backend

**Option A: Using the script (macOS/Linux)**
```bash
./start_backend.sh
```

**Option B: Manual**
```bash
cd backend
source ../venv/bin/activate  # On Windows: ..\venv\Scripts\activate
uvicorn main:app --reload --port 8000
```

**Note**: First run will download AI models (~500MB+). This may take 5-10 minutes.

## Step 3: Start Frontend

**Option A: Using the script (macOS/Linux)**
```bash
./start_frontend.sh
```

**Option B: Manual**
```bash
cd frontend/react-app
npm start
```

## Step 4: Access the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Testing the Application

1. Open http://localhost:3000 in your browser
2. Enter a stock symbol (e.g., "AAPL")
3. Enter a news article URL (try a financial news site)
4. Click "Analyze Sentiment"
5. View the results!

## Troubleshooting

### Backend won't start
- Check MySQL is running: `mysql -u root -p`
- Verify database exists: `SHOW DATABASES;`
- Check database credentials in `backend/database.py`

### Frontend can't connect to backend
- Ensure backend is running on port 8000
- Check browser console for errors
- Verify CORS is enabled (it should be by default)

### Models taking too long to download
- This is normal on first run
- Models are cached after first download
- Ensure stable internet connection

### Article extraction fails
- Some websites block article extraction
- Try different news sources
- Ensure URL is accessible

