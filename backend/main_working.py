"""
Trading Bot - Main Entry Point (Working Version)
Simplified main.py that works with existing code
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from datetime import datetime

# Create FastAPI app
app = FastAPI(
    title="Trading Bot API - Working Version",
    description="Simplified bot that works with existing files",
    version="working"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple imports that should work
try:
    from app.services.paper_trading_manager import PaperTradingManager
    print("✅ PaperTradingManager imported successfully")
    trading_manager = PaperTradingManager()
except Exception as e:
    print(f"❌ Error importing PaperTradingManager: {e}")
    trading_manager = None

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Trading Bot API - Working Version",
        "status": "running",
        "timestamp": datetime.utcnow().isoformat(),
        "trading_manager": "loaded" if trading_manager else "failed"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "trading_manager": "operational" if trading_manager else "failed",
        "timestamp": datetime.utcnow().isoformat()
    }

# Basic endpoints using direct trading manager
@app.get("/api/v1/trading/positions")
async def get_positions():
    """Get all positions"""
    if not trading_manager:
        return {"error": "Trading manager not available"}
    
    try:
        positions = trading_manager.get_positions()
        return {
            "success": True,
            "positions": positions,
            "count": len(positions),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/v1/trading/positions/{position_id}/close")
async def close_position(position_id: int):
    """Close a position manually"""
    if not trading_manager:
        return {"error": "Trading manager not available"}
    
    try:
        result = trading_manager.close_position_manually(position_id)
        return result
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/v1/trading/status")
async def get_status():
    """Get trading status"""
    if not trading_manager:
        return {"error": "Trading manager not available"}
    
    try:
        status = trading_manager.get_status()
        return status
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/v1/trading/reset")
async def reset_system():
    """Reset trading system"""
    if not trading_manager:
        return {"error": "Trading manager not available"}
    
    try:
        result = trading_manager.reset_system()
        return result
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    print("🚀 Starting Trading Bot - Working Version")
    print("📁 Using existing files without modifications")
    print("🌐 Server will be available at http://localhost:8000")
    print("🔧 Simple mode - basic functionality only")
    print("-" * 50)
    
    uvicorn.run(
        "main_working:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
