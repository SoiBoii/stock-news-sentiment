import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Support environment variable or use default
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:sai56a23@localhost/stockdb"
)

# Add connection pool settings for better performance
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # Verify connections before using
    pool_recycle=3600,   # Recycle connections after 1 hour
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
