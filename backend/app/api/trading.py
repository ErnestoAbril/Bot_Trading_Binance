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

@router.delete("/positions/clean-invalid")
async def clean_invalid_positions(service = Depends(get_trading_service)):
    """Clean positions with quantity 0.0 (invalid positions from previous bugs)"""
    try:
        if not service.settings.PAPER_TRADING_MODE:
            raise HTTPException(status_code=400, detail="This operation is only available in paper trading mode")
            
        # Get current positions
        positions = service.paper_manager.positions
        
        # Count invalid positions (quantity == 0.0)
        invalid_positions = [pos for pos in positions if pos.quantity == 0.0]
        valid_positions = [pos for pos in positions if pos.quantity > 0.0]
        
        # Update positions list to only include valid positions
        service.paper_manager.positions = valid_positions
        
        # Save updated positions
        service.paper_manager._save_data()
        
        logger.info(f"Cleaned {len(invalid_positions)} invalid positions (quantity=0.0)")
        
        return {
            "success": True,
            "message": f"Cleaned {len(invalid_positions)} invalid positions",
            "positions_removed": len(invalid_positions),
            "positions_remaining": len(valid_positions),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error cleaning invalid positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/positions/open")
async def get_open_positions_only(service = Depends(get_trading_service)):
    """Get only open/active positions"""
    try:
        if not service.settings.PAPER_TRADING_MODE:
            return {"success": True, "positions": [], "message": "Real trading not implemented"}
            
        # Get only open positions
        all_positions = service.paper_manager.positions
        open_positions = [pos for pos in all_positions if pos.status == "open"]
        
        # Convert to dict for JSON serialization
        open_positions_dict = [
            {
                "id": pos.id,
                "symbol": pos.symbol,
                "side": pos.side,
                "entry_price": pos.entry_price,
                "quantity": pos.quantity,
                "entry_time": pos.entry_time,
                "stop_loss": pos.stop_loss,
                "take_profit": pos.take_profit,
                "status": pos.status,
                "exit_price": pos.exit_price,
                "exit_time": pos.exit_time,
                "pnl_usdt": pos.pnl_usdt,
                "pnl_percentage": pos.pnl_percentage,
                "fees_paid": pos.fees_paid
            }
            for pos in open_positions
        ]
        
        # Calculate summary for open positions only
        total_invested = sum(pos.quantity * pos.entry_price for pos in open_positions if pos.quantity > 0)
        
        return {
            "success": True,
            "positions": open_positions_dict,
            "summary": {
                "open_positions": len(open_positions),
                "total_invested": round(total_invested, 2),
                "balance_usdt": service.paper_manager.balance_usdt,
                "total_portfolio_value": service.paper_manager.balance_usdt + total_invested
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting open positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/positions/closed")
async def get_closed_positions(service = Depends(get_trading_service)):
    """Get only closed positions (completed trades history)"""
    try:
        if not service.settings.PAPER_TRADING_MODE:
            return {"success": True, "positions": [], "message": "Real trading not implemented"}
            
        # Get only closed positions
        all_positions = service.paper_manager.positions
        closed_positions = [pos for pos in all_positions if pos.status in ["closed", "stopped", "profit_taken"]]
        
        # Convert to dict for JSON serialization
        closed_positions_dict = [
            {
                "id": pos.id,
                "symbol": pos.symbol,
                "side": pos.side,
                "entry_price": pos.entry_price,
                "quantity": pos.quantity,
                "entry_time": pos.entry_time,
                "exit_price": pos.exit_price,
                "exit_time": pos.exit_time,
                "status": pos.status,
                "pnl_usdt": pos.pnl_usdt,
                "pnl_percentage": pos.pnl_percentage,
                "fees_paid": pos.fees_paid,
                "stop_loss": pos.stop_loss,
                "take_profit": pos.take_profit
            }
            for pos in closed_positions
        ]
        
        # Calculate summary for closed positions
        total_pnl = sum(pos.pnl_usdt for pos in closed_positions)
        winning_trades = len([pos for pos in closed_positions if pos.pnl_usdt > 0])
        total_closed = len(closed_positions)
        
        return {
            "success": True,
            "positions": closed_positions_dict,
            "summary": {
                "total_closed_positions": total_closed,
                "total_pnl_usdt": round(total_pnl, 2),
                "winning_trades": winning_trades,
                "losing_trades": total_closed - winning_trades,
                "win_rate": round((winning_trades / total_closed * 100) if total_closed > 0 else 0, 2)
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting closed positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/positions")
async def get_open_positions(service = Depends(get_trading_service)):
    """Get current open positions (Paper Trading)"""
    try:
        if service.settings.PAPER_TRADING_MODE:
            portfolio = service.paper_manager.get_portfolio_summary()
            return {
                "success": True,
                "positions": portfolio.get("positions", []),
                "summary": {
                    "open_positions": portfolio.get("open_positions", 0),
                    "total_invested": portfolio.get("total_invested_usdt", 0),
                    "balance_usdt": portfolio.get("balance_usdt", 0),
                    "total_portfolio_value": portfolio.get("total_portfolio_value", 0)
                },
                "timestamp": datetime.utcnow().isoformat()
            }
        else:
            # Para trading real, obtener posiciones reales
            return {
                "success": True,
                "positions": [],
                "message": "Real trading positions not implemented yet",
                "timestamp": datetime.utcnow().isoformat()
            }
        
    except Exception as e:
        logger.error(f"Error getting positions: {e}")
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
    """Get trades history - returns all valid trades (open + closed), filtering out invalid ones"""
    try:
        if service.settings.PAPER_TRADING_MODE:
            # Get all positions and filter out invalid ones (quantity = 0)
            all_positions = service.paper_manager.positions
            valid_positions = [pos for pos in all_positions if pos.quantity > 0.0]
            
            # Sort by entry time (newest first) and limit
            valid_positions = sorted(valid_positions, 
                                   key=lambda x: x.entry_time, 
                                   reverse=True)[:limit]
            
            # Convert to dict format for frontend compatibility
            trades = [
                {
                    "id": pos.id,
                    "symbol": pos.symbol,
                    "type": pos.side.upper(),  # BUY/SELL for frontend compatibility
                    "side": pos.side,
                    "entry_price": pos.entry_price,
                    "quantity": pos.quantity,
                    "entry_time": pos.entry_time,
                    "exit_price": pos.exit_price,
                    "exit_time": pos.exit_time,
                    "status": pos.status,
                    "pnl_usdt": pos.pnl_usdt,
                    "pnl_percentage": pos.pnl_percentage,
                    "fees_paid": pos.fees_paid,
                    "stop_loss": pos.stop_loss,
                    "take_profit": pos.take_profit,
                    "value_usdt": round(pos.quantity * pos.entry_price, 2) if pos.quantity else 0.0
                }
                for pos in valid_positions
            ]
        else:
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

@router.post("/positions/{position_id}/close")
async def close_position_manually(
    position_id: str,
    service = Depends(get_trading_service),
    binance = Depends(get_binance_service)
):
    """Close a specific position manually at current market price"""
    try:
        if not service.settings.PAPER_TRADING_MODE:
            raise HTTPException(status_code=400, detail="Manual position closing currently only available in paper trading mode")
        
        # Get current price
        current_price = await binance.get_current_price("BTCUSDT")
        if not current_price:
            raise HTTPException(status_code=500, detail="Could not get current BTC price")
        
        # Close the position
        result = await service.paper_manager.close_position_manually(position_id, current_price)
        
        if not result:
            raise HTTPException(status_code=404, detail=f"Position {position_id} not found or already closed")
        
        return {
            "success": True,
            "message": f"Position {position_id} closed manually",
            "close_result": result,
            "close_price": current_price,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error closing position manually: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/positions/open/manual-close")
async def get_positions_for_manual_close(service = Depends(get_trading_service)):
    """Get all open positions that can be closed manually"""
    try:
        if not service.settings.PAPER_TRADING_MODE:
            raise HTTPException(status_code=400, detail="Manual position management only available in paper trading mode")
        
        positions = service.paper_manager.get_open_positions_for_manual_close()
        
        return {
            "success": True,
            "open_positions": positions,
            "total_positions": len(positions),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting positions for manual close: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/positions/summary")
async def get_positions_summary():
    """Get detailed summary of all positions"""
    try:
        if not trading_service:
            raise HTTPException(status_code=503, detail="Trading service not initialized")
            
        summary = trading_service.paper_manager.get_positions_summary()
        return {
            "success": True,
            "summary": summary,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting positions summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/positions/cleanup")
async def cleanup_positions():
    """Clean up duplicate or inconsistent positions"""
    try:
        if not trading_service:
            raise HTTPException(status_code=503, detail="Trading service not initialized")
            
        result = trading_service.paper_manager.cleanup_duplicate_positions()
        return {
            "success": True,
            "cleanup_result": result,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error cleaning up positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/positions/reset")
async def reset_all_positions():
    """⚠️ DANGEROUS: Reset all positions (for testing only)"""
    try:
        if not trading_service:
            raise HTTPException(status_code=503, detail="Trading service not initialized")
            
        original_count = len(trading_service.paper_manager.positions)
        trading_service.paper_manager.positions = []
        trading_service.paper_manager._save_data()
        
        logger.warning(f"🔥 ALL POSITIONS RESET: {original_count} positions deleted")
        
        return {
            "success": True,
            "message": f"All positions reset. {original_count} positions deleted.",
            "positions_deleted": original_count,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error resetting positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))
