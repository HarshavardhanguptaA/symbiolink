from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import health, recommendation
import os

app = FastAPI(title="SymbioLink API")

origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(recommendation.router, prefix="/api")
