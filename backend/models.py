from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from sqlalchemy.sql import func
from database import Base

class SentimentResult(Base):
    __tablename__ = "sentiment_results"

    id = Column(Integer, primary_key=True, index=True)
    stock = Column(String(20))
    positive = Column(Float)
    negative = Column(Float)
    neutral = Column(Float)
    compound = Column(Float)
    sentiment = Column(String(20))
    summary = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
