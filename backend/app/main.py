from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import recommendation, network

app = FastAPI(title="SymbioLink API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recommendation.router, prefix="/api", tags=["recommendation"])
app.include_router(network.router, prefix="/api/network", tags=["network"])

@app.get("/health")
def health_check():
    return {"status": "ok"}
