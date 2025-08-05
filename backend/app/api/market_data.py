"""
Market Data API endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, List, Optional
from datetime import datetime

from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

# Global references (will be set in main.py)
binance_service = None
ema_strategy = None

def get_binance_service():
    """Dependency to get binance service"""
    if not binance_service:
        raise HTTPException(status_code=503, detail="Binance service not available")
    return binance_service

def get_ema_strategy():
    """Dependency to get EMA strategy"""
    if not ema_strategy:
        raise HTTPException(status_code=503, detail="EMA strategy not available")
    return ema_strategy

@router.get("/price/{symbol}")
async def get_current_price(symbol: str, exchange = Depends(get_binance_service)):
    """Get current price for a symbol"""
    try:
        price = await exchange.get_current_price(symbol)
        if price is None:
            raise HTTPException(status_code=404, detail=f"Price not found for {symbol}")
        
        return {
            "symbol": symbol,
            "price": price,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting price for {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/klines/{symbol}")
async def get_klines(
    symbol: str,
    timeframe: str = "1m",
    limit: int = 100,
    exchange = Depends(get_binance_service)
):
    """Get klines/candlestick data"""
    try:
        klines = await exchange.get_klines(symbol, timeframe, limit)
        return {
            "symbol": symbol,
            "timeframe": timeframe,
            "klines": klines,
            "count": len(klines),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting klines for {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/ema-analysis/{symbol}")
async def get_ema_analysis(
    symbol: str,
    timeframe: str = "1m",
    limit: int = 100,
    exchange = Depends(get_binance_service),
    strategy = Depends(get_ema_strategy)
):
    """Get EMA analysis for a symbol"""
    try:
        # Get klines data
        klines = await exchange.get_klines(symbol, timeframe, limit)
        if not klines:
            raise HTTPException(status_code=404, detail=f"No data found for {symbol}")
        
        # Calculate EMAs
        ema_data = strategy.calculate_emas(klines)
        
        # Get market analysis
        market_analysis = strategy.analyze_market_condition(ema_data)
        
        return {
            "symbol": symbol,
            "timeframe": timeframe,
            "ema_data": {
                "ema_fast": ema_data["ema_fast"][-20:],  # Last 20 values
                "ema_slow": ema_data["ema_slow"][-20:],
                "prices": ema_data["prices"][-20:],
                "timestamps": ema_data["timestamps"][-20:]
            },
            "market_analysis": market_analysis,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting EMA analysis for {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/market-overview")
async def get_market_overview(exchange = Depends(get_binance_service)):
    """Get market overview"""
    try:
        # Get data for main trading pairs
        symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT"]
        overview = {}
        
        for symbol in symbols:
            price = await exchange.get_current_price(symbol)
            overview[symbol] = {
                "price": price,
                "timestamp": datetime.utcnow().isoformat()
            }
        
        return {
            "overview": overview,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting market overview: {e}")
        raise HTTPException(status_code=500, detail=str(e))
