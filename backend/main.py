from fastapi import FastAPI
from database import engine, Base
from routes.stock import router
from fastapi.middleware.cors import CORSMiddleware

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Stock News Sentiment Analysis API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api", tags=["stock"])

@app.get("/")
def root():
    return {"message": "Stock News Sentiment Analysis API", "docs": "/docs"}
