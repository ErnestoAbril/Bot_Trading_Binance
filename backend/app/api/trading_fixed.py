"""
Trading API endpoints for manual position management
Version 1.1.1 - Simplified for current architecture
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import logging
from datetime import datetime

# Import our working paper trading manager
from app.services.paper_trading_manager import PaperTradingManager

# Setup router
router = APIRouter()

# Initialize trading manager as global instance
trading_manager = PaperTradingManager()

# Simple logger setup
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

@router.get("/status")
async def get_trading_status() -> Dict[str, Any]:
    """Get current trading system status"""
    try:
        return trading_manager.get_status()
    except Exception as e:
        logger.error(f"Error getting trading status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/positions")
async def get_positions() -> Dict[str, Any]:
    """Get all current positions"""
    try:
        positions = trading_manager.get_positions()
        return {
            "success": True,
            "positions": positions,
            "count": len(positions),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/positions/{position_id}/close")
async def close_position_manually(position_id: int) -> Dict[str, Any]:
    """Close a specific position manually"""
    try:
        result = trading_manager.close_position_manually(position_id)
        
        if result["success"]:
            logger.info(f"✅ Position {position_id} closed manually")
            return result
        else:
            logger.warning(f"❌ Failed to close position {position_id}: {result.get('message', 'Unknown error')}")
            raise HTTPException(status_code=400, detail=result.get("message", "Failed to close position"))
            
    except Exception as e:
        logger.error(f"Error closing position {position_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/reset")
async def reset_trading_system() -> Dict[str, Any]:
    """Reset trading system - close all positions"""
    try:
        result = trading_manager.reset_system()
        
        if result["success"]:
            logger.info("🔄 Trading system reset successfully")
            return result
        else:
            logger.warning(f"❌ Failed to reset system: {result.get('message', 'Unknown error')}")
            raise HTTPException(status_code=400, detail=result.get("message", "Failed to reset system"))
            
    except Exception as e:
        logger.error(f"Error resetting trading system: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/positions/count")
async def get_position_count() -> Dict[str, Any]:
    """Get current position count"""
    try:
        positions = trading_manager.get_positions()
        return {
            "success": True,
            "count": len(positions),
            "max_allowed": 3,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting position count: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/positions/{position_id}/simulate-close")
async def simulate_close_position(position_id: int) -> Dict[str, Any]:
    """Simulate closing a position without actually closing it"""
    try:
        # Find the position
        positions = trading_manager.get_positions()
        position = next((p for p in positions if p["position_id"] == position_id), None)
        
        if not position:
            raise HTTPException(status_code=404, detail=f"Position {position_id} not found")
        
        # Simulate the close calculation
        current_price = 45000.0  # Mock current price
        entry_price = position["entry_price"]
        position_size = position["position_size"]
        
        # Calculate P&L
        if position["side"] == "BUY":
            pnl = (current_price - entry_price) * position_size
        else:
            pnl = (entry_price - current_price) * position_size
        
        # Calculate fees (using realistic 0.3% total)
        exit_fee = current_price * position_size * 0.001  # 0.1% exit fee
        spread_cost = current_price * position_size * 0.0005  # 0.05% spread
        total_fees = exit_fee + spread_cost
        
        net_pnl = pnl - total_fees
        
        return {
            "success": True,
            "simulation": {
                "position_id": position_id,
                "entry_price": entry_price,
                "current_price": current_price,
                "gross_pnl": round(pnl, 2),
                "exit_fee": round(exit_fee, 2),
                "spread_cost": round(spread_cost, 2),
                "total_fees": round(total_fees, 2),
                "net_pnl": round(net_pnl, 2),
                "pnl_percentage": round((net_pnl / (entry_price * position_size)) * 100, 2)
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error simulating close for position {position_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def trading_health_check() -> Dict[str, Any]:
    """Health check for trading API"""
    try:
        status = trading_manager.get_status()
        return {
            "status": "healthy",
            "trading_system": "operational",
            "position_count": len(trading_manager.get_positions()),
            "paper_trading": True,
            "features": [
                "manual_position_closing",
                "realistic_fees",
                "position_limits",
                "system_reset"
            ],
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Trading health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }
