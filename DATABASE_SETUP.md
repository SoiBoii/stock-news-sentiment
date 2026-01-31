# Database Setup Guide

## Quick Setup (Using Root User)

If you want to use the MySQL root user, run these commands:

```sql
CREATE DATABASE IF NOT EXISTS stockdb;
USE stockdb;
```

Then update `backend/database.py` with your root password:
```python
DATABASE_URL = "mysql+pymysql://root:YOUR_ROOT_PASSWORD@localhost/stockdb"
```

## Recommended Setup (Using Dedicated User)

For better security, create a dedicated database user:

```sql
-- 1. Create the database
CREATE DATABASE IF NOT EXISTS stockdb;

-- 2. Create a dedicated user
CREATE USER IF NOT EXISTS 'stockuser'@'localhost' IDENTIFIED BY 'stockpassword';

-- 3. Grant privileges
GRANT ALL PRIVILEGES ON stockdb.* TO 'stockuser'@'localhost';
FLUSH PRIVILEGES;
```

Then update `backend/database.py`:
```python
DATABASE_URL = "mysql+pymysql://stockuser:stockpassword@localhost/stockdb"
```

## Running the SQL Script

### Option 1: Using MySQL Command Line
```bash
mysql -u root -p < database_setup.sql
```

### Option 2: Interactive MySQL Session
```bash
mysql -u root -p
```
Then copy and paste the SQL commands from `database_setup.sql`

### Option 3: Using MySQL Workbench
1. Open MySQL Workbench
2. Connect to your MySQL server
3. Open `database_setup.sql`
4. Execute the script

## Verify Setup

After running the setup, verify the database exists:

```sql
SHOW DATABASES LIKE 'stockdb';
```

You should see `stockdb` in the list.

## Important Notes

1. **Tables are created automatically**: The application uses SQLAlchemy to create tables automatically when you first run it. You don't need to create tables manually.

2. **Default Configuration**: The default configuration in `database.py` uses:
   - User: `root`
   - Password: `password`
   - Database: `stockdb`
   - Host: `localhost`

3. **Change Password**: Make sure to change the default password in production!

4. **Environment Variable**: You can also set the database URL using an environment variable:
   ```bash
   export DATABASE_URL="mysql+pymysql://user:password@localhost/stockdb"
   ```

## Troubleshooting

### Error: Access Denied
- Make sure MySQL is running: `sudo service mysql start` (Linux) or check MySQL in System Preferences (macOS)
- Verify your MySQL root password
- Check if the user has proper permissions

### Error: Database Already Exists
- This is fine! The `CREATE DATABASE IF NOT EXISTS` command will skip creation if it already exists
- You can proceed with the setup

### Error: Can't Connect to MySQL Server
- Ensure MySQL service is running
- Check if MySQL is listening on the correct port (default: 3306)
- Verify firewall settings if connecting remotely

