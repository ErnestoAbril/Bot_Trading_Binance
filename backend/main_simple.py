"""
Bot de Trading Binance - Version 1.1.1
FastAPI application with manual position closing
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from datetime import datetime

# Create FastAPI app
app = FastAPI(
    title="Trading Bot API v1.1.1",
    description="Manual Position Closing System",
    version="1.1.1"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and include the trading router with working endpoints
from app.api.trading import router as trading_router
app.include_router(trading_router, prefix="/api/v1/trading", tags=["trading"])

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Trading Bot API v1.1.1",
        "status": "running",
        "features": [
            "Manual position closing",
            "Realistic trading fees (0.3%)",
            "Position limits (max 3)",
            "Enhanced UI confirmations"
        ],
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.1.1",
        "timestamp": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    print("🚀 Iniciando Trading Bot v1.1.1")
    print("📊 Sistema de cierre manual de posiciones")
    print("🌐 Servidor en http://localhost:8000")
    print("-" * 40)
    
    uvicorn.run(
        "main_simple:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
