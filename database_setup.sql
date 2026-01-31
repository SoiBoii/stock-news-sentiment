-- ============================================
-- Stock News Sentiment Analysis - Database Setup
-- ============================================

-- Step 1: Create the database
CREATE DATABASE IF NOT EXISTS stockdb;
USE stockdb;

-- Step 2: Create a dedicated user (recommended for production)
-- Option A: If you want to use root user, skip this step
-- Option B: Create a dedicated user (recommended)
CREATE USER IF NOT EXISTS 'stockuser'@'localhost' IDENTIFIED BY 'stockpassword';

-- Step 3: Grant privileges to the user
GRANT ALL PRIVILEGES ON stockdb.* TO 'stockuser'@'localhost';
FLUSH PRIVILEGES;

-- Step 4: Verify the database was created
SHOW DATABASES LIKE 'stockdb';

-- Step 5: Verify user permissions (optional)
SHOW GRANTS FOR 'stockuser'@'localhost';

-- ============================================
-- Notes:
-- ============================================
-- 1. The tables will be created automatically by SQLAlchemy when you run the app
-- 2. If using root user, update database.py:
--    DATABASE_URL = "mysql+pymysql://root:YOUR_ROOT_PASSWORD@localhost/stockdb"
--
-- 3. If using dedicated user, update database.py:
--    DATABASE_URL = "mysql+pymysql://stockuser:stockpassword@localhost/stockdb"
--
-- 4. To run this script:
--    mysql -u root -p < database_setup.sql
--    OR
--    mysql -u root -p
--    Then copy and paste the commands above
-- ============================================

