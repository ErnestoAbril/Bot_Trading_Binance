"""
Signals API endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, List, Optional
from datetime import datetime

from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

# Global references (will be set in main.py)
ema_strategy = None
binance_service = None

def get_ema_strategy():
    """Dependency to get EMA strategy"""
    if not ema_strategy:
        raise HTTPException(status_code=503, detail="EMA strategy not available")
    return ema_strategy

def get_binance_service():
    """Dependency to get Binance service"""
    if not binance_service:
        raise HTTPException(status_code=503, detail="Binance service not available")
    return binance_service

@router.get("/recent")
async def get_recent_signals(limit: int = 20, strategy = Depends(get_ema_strategy)):
    """Get recent trading signals"""
    try:
        signals = strategy.get_recent_signals(limit)
        return {
            "signals": signals,
            "count": len(signals),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting recent signals: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
async def get_signal_statistics(strategy = Depends(get_ema_strategy)):
    """Get signal statistics"""
    try:
        stats = strategy.get_strategy_stats()
        return {
            "statistics": stats,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting signal statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/current-analysis")
async def get_current_market_analysis(
    symbol: str = "BTCUSDT",
    strategy = Depends(get_ema_strategy),
    exchange = Depends(get_binance_service)
):
    """Get current market analysis based on EMAs"""
    try:
        # Get current market data
        klines = await exchange.get_klines(symbol, "1m", limit=100)
        if not klines:
            raise HTTPException(status_code=404, detail=f"No data found for {symbol}")
        
        # Calculate EMAs
        ema_data = strategy.calculate_emas(klines)
        
        # Get market analysis
        market_analysis = strategy.analyze_market_condition(ema_data)
        
        # Store the analysis in strategy for future reference
        strategy.last_analysis = market_analysis
        
        return {
            "symbol": symbol,
            "timeframe": "1m",
            "analysis": market_analysis,
            "timestamp": datetime.utcnow().isoformat(),
            "ema_config": {
                "fast_period": strategy.fast_period,
                "slow_period": strategy.slow_period
            }
        }
    except Exception as e:
        logger.error(f"Error getting current analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))
