"""
Trading API endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, List, Optional
from datetime import datetime

from app.core.config import get_settings
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

# Global references (will be set in main.py)
trading_service = None
binance_service = None

def get_trading_service():
    """Dependency to get trading service"""
    if not trading_service:
        raise HTTPException(status_code=503, detail="Trading service not available")
    return trading_service

def get_binance_service():
    """Dependency to get binance service"""
    if not binance_service:
        raise HTTPException(status_code=503, detail="Binance service not available")
    return binance_service

@router.get("/portfolio")
async def get_portfolio(service: object = Depends(get_trading_service)):
    """Get current portfolio status (Paper Trading)"""
    try:
        portfolio = service.get_portfolio_status()
        return {
            "success": True,
            "portfolio": portfolio,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting portfolio: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status")
async def get_trading_status(service = Depends(get_trading_service)):
    """Get current trading status"""
    try:
        portfolio = await service.get_portfolio_status()
        statistics = service.get_trading_statistics()
        
        return {
            "status": "active" if service.is_active() else "inactive",
            "auto_trading": service.auto_trading,
            "timestamp": datetime.utcnow().isoformat(),
            "portfolio": portfolio,
            "statistics": statistics
        }
    except Exception as e:
        logger.error(f"Error getting trading status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/start")
async def start_trading(service = Depends(get_trading_service)):
    """Start trading service"""
    try:
        await service.start()
        return {"message": "Trading started", "status": "active"}
    except Exception as e:
        logger.error(f"Error starting trading: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/stop")
async def stop_trading(service = Depends(get_trading_service)):
    """Stop trading service"""
    try:
        await service.stop()
        return {"message": "Trading stopped", "status": "inactive"}
    except Exception as e:
        logger.error(f"Error stopping trading: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/toggle-auto")
async def toggle_auto_trading(service = Depends(get_trading_service)):
    """Toggle automatic trading"""
    try:
        auto_status = service.toggle_auto_trading()
        return {
            "message": f"Auto trading {'enabled' if auto_status else 'disabled'}",
            "auto_trading": auto_status
        }
    except Exception as e:
        logger.error(f"Error toggling auto trading: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trades")
async def get_trades_history(limit: int = 50, service = Depends(get_trading_service)):
    """Get trades history"""
    try:
        trades = service.get_recent_trades(limit)
        return {
            "trades": trades,
            "total": len(trades),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting trades: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/portfolio")
async def get_portfolio(service = Depends(get_trading_service)):
    """Get current portfolio status"""
    try:
        portfolio = await service.get_portfolio_status()
        return portfolio
    except Exception as e:
        logger.error(f"Error getting portfolio: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/balance")
async def get_account_balance(exchange = Depends(get_binance_service)):
    """Get account balance"""
    try:
        balance = await exchange.get_account_balance()
        return {
            "balance": balance,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting balance: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/orders")
async def get_open_orders(symbol: Optional[str] = None, exchange = Depends(get_binance_service)):
    """Get open orders"""
    try:
        orders = await exchange.get_open_orders(symbol)
        return {
            "orders": orders,
            "count": len(orders),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting orders: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/execute-manual-trade")
async def execute_manual_trade(
    symbol: str,
    side: str,
    amount: float,
    order_type: str = "market",
    price: Optional[float] = None,
    exchange = Depends(get_binance_service)
):
    """Execute a manual trade"""
    try:
        if order_type.lower() == "market":
            order = await exchange.place_market_order(symbol, side, amount)
        elif order_type.lower() == "limit" and price:
            order = await exchange.place_limit_order(symbol, side, amount, price)
        else:
            raise HTTPException(status_code=400, detail="Invalid order type or missing price for limit order")
        
        if order:
            return {
                "message": "Trade executed successfully",
                "order": order,
                "timestamp": datetime.utcnow().isoformat()
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to execute trade")
            
    except Exception as e:
        logger.error(f"Error executing manual trade: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ===== NUEVOS ENDPOINTS PARA CONTROL DE TRADING MODE =====

@router.get("/trading-mode")
async def get_trading_mode(
    binance = Depends(get_binance_service)
):
    """Obtener estado actual del modo de trading"""
    try:
        status = binance.get_trading_mode_status()
        return {
            "mode": "real_trading" if status['real_trading'] else "paper_trading",
            "paper_trading": status['paper_trading'],
            "real_trading": status['real_trading'],
            "has_credentials": status['has_credentials'],
            "connected": status['connected'],
            "paper_balance": status['paper_balance']
        }
    except Exception as e:
        logger.error(f"Error getting trading mode: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/toggle-real-trading")
async def toggle_real_trading(
    enable: bool,
    binance = Depends(get_binance_service)
):
    """Activar/desactivar trading real (requiere confirmación del usuario)"""
    try:
        result = binance.toggle_trading_mode(enable_real_trading=enable)
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['message'])
        
        logger.warning(f"🚨 Trading mode cambiado: {'REAL' if enable else 'PAPER'}")
        return {
            "success": True,
            "message": result['message'],
            "mode": result['mode'],
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error toggling trading mode: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/execute-trade-smart")
async def execute_trade_smart(
    symbol: str,
    side: str,
    amount: float,
    binance = Depends(get_binance_service)
):
    """Ejecutar trade inteligente (paper o real según configuración)"""
    try:
        # Validar parámetros
        if side.lower() not in ['buy', 'sell']:
            raise HTTPException(status_code=400, detail="Side must be 'buy' or 'sell'")
        
        if amount <= 0:
            raise HTTPException(status_code=400, detail="Amount must be positive")
        
        # Ejecutar orden
        result = await binance.place_order_smart(symbol, side, amount)
        
        if result:
            mode = "REAL" if not binance.settings.PAPER_TRADING_MODE else "PAPER"
            logger.info(f"{mode} Trade ejecutado: {side.upper()} {amount} {symbol}")
            
            return {
                "success": True,
                "message": f"Trade ejecutado en modo {mode}",
                "trade": result,
                "mode": result.get('mode', 'unknown'),
                "timestamp": datetime.utcnow().isoformat()
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to execute trade")
            
    except Exception as e:
        logger.error(f"Error executing smart trade: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/paper-balance")
async def get_paper_balance(
    binance = Depends(get_binance_service)
):
    """Obtener balance de paper trading"""
    try:
        balance = await binance.get_account_balance()
        return {
            "balance": balance,
            "mode": balance.get('mode', 'unknown'),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting paper balance: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/reset-paper-balance")
async def reset_paper_balance(
    binance = Depends(get_binance_service)
):
    """Resetear balance de paper trading al valor inicial"""
    try:
        settings = get_settings()
        binance.paper_balance = {
            'USDT': settings.PAPER_INITIAL_BALANCE,
            'BTC': 0.0
        }
        
        logger.info(f"Paper balance reseteado a {settings.PAPER_INITIAL_BALANCE} USDT")
        return {
            "success": True,
            "message": "Paper balance reseteado",
            "new_balance": binance.paper_balance.copy(),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error resetting paper balance: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ===== ENDPOINTS PARA MANEJO DE POSICIONES =====

@router.get("/positions/open")
async def get_open_positions(service = Depends(get_trading_service)):
    """Obtener todas las posiciones abiertas"""
    try:
        positions = service.get_open_positions()
        return {
            "success": True,
            "positions": positions,
            "count": len(positions),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting open positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/positions/closed")
async def get_closed_positions(limit: int = 50, service = Depends(get_trading_service)):
    """Obtener posiciones cerradas"""
    try:
        positions = service.get_closed_positions(limit)
        return {
            "success": True,
            "positions": positions,
            "count": len(positions),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting closed positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/positions/{position_id}/close")
async def close_position_manually(
    position_id: str, 
    service = Depends(get_trading_service),
    binance = Depends(get_binance_service)
):
    """Cerrar una posición manualmente"""
    try:
        # Obtener precio actual
        current_price = await binance.get_current_price("BTCUSDT")
        
        # Cerrar posición
        result = service.close_position_manually(position_id, current_price)
        
        if result["success"]:
            logger.info(f"✅ Posición {position_id} cerrada manualmente")
            return {
                "success": True,
                "message": "Posición cerrada exitosamente",
                "close_price": current_price,
                "close_result": result["position"],
                "timestamp": datetime.utcnow().isoformat()
            }
        else:
            raise HTTPException(status_code=400, detail=result["error"])
            
    except Exception as e:
        logger.error(f"Error closing position {position_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
