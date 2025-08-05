"""
Trading service - Orchestrates trading operations
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any

from app.services.binance_service import BinanceService
from app.strategies.ema_cross import EMACrossStrategy
from app.core.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

class TradingService:
    """Main trading service that coordinates strategy and execution"""
    
    def __init__(self, exchange_service: BinanceService, strategy: EMACrossStrategy):
        self.exchange = exchange_service
        self.strategy = strategy
        self.settings = get_settings()
        
        # Trading state
        self.active = False
        self.auto_trading = self.settings.AUTO_TRADING_ENABLED
        self.position = None  # Current position: None, 'long', 'short'
        self.open_orders = []
        
        # Risk management
        self.max_position_size = self.settings.TRADE_AMOUNT
        self.max_open_positions = self.settings.MAX_OPEN_POSITIONS
        
        # Trade history
        self.trades_history = []
        self.load_trades_history()
        
        logger.info("🔧 Trading Service inicializado")
    
    def is_active(self) -> bool:
        """Check if trading service is active"""
        return self.active and self.exchange.is_connected()
    
    async def start(self):
        """Start trading service"""
        self.active = True
        logger.info("▶️ Trading Service iniciado")
    
    async def stop(self):
        """Stop trading service"""
        self.active = False
        logger.info("⏹️ Trading Service detenido")
    
    async def check_signals(self) -> Optional[Dict]:
        """Check for new trading signals"""
        if not self.is_active():
            return None
        
        try:
            # Get market data
            klines = await self.exchange.get_klines(
                symbol=self.strategy.symbol,
                timeframe=self.strategy.timeframe,
                limit=100
            )
            
            if not klines:
                return None
            
            # Calculate EMAs
            ema_data = self.strategy.calculate_emas(klines)
            
            # Detect cross signal
            signal = self.strategy.detect_cross(ema_data)
            
            if signal:
                # Add market analysis
                market_condition = self.strategy.analyze_market_condition(ema_data)
                signal["market_analysis"] = market_condition
                
                # Add risk assessment
                signal["risk_assessment"] = await self.assess_trade_risk(signal)
                
                logger.info(f"📡 Nueva señal: {signal['type']} - Confianza: {signal['confidence']:.2f}")
            
            return signal
            
        except Exception as e:
            logger.error(f"❌ Error verificando señales: {e}")
            return None
    
    async def assess_trade_risk(self, signal: Dict) -> Dict:
        """Assess risk for a potential trade"""
        try:
            # Get account balance
            balance = await self.exchange.get_account_balance()
            usdt_balance = balance.get('USDT', 0)
            
            # Calculate position size
            position_size = min(self.max_position_size, usdt_balance * 0.1)  # Max 10% of balance
            
            # Check if we have enough balance
            sufficient_balance = usdt_balance >= position_size
            
            # Check position limits
            within_limits = len(self.open_orders) < self.max_open_positions
            
            risk_level = "low"
            if signal['confidence'] < 0.6:
                risk_level = "high"
            elif signal['confidence'] < 0.8:
                risk_level = "medium"
            
            return {
                "position_size_usdt": position_size,
                "available_balance": usdt_balance,
                "sufficient_balance": sufficient_balance,
                "within_position_limits": within_limits,
                "risk_level": risk_level,
                "can_trade": sufficient_balance and within_limits,
                "recommendation": "EXECUTE" if sufficient_balance and within_limits and signal['confidence'] > 0.6 else "SKIP"
            }
            
        except Exception as e:
            logger.error(f"❌ Error evaluando riesgo: {e}")
            return {"can_trade": False, "error": str(e)}
    
    async def execute_trade(self, signal: Dict) -> Optional[Dict]:
        """Execute a trade based on signal"""
        if not signal or not signal.get("risk_assessment", {}).get("can_trade", False):
            logger.warning("⚠️ Trade no ejecutado - No cumple criterios de riesgo")
            return None
        
        try:
            symbol = signal["symbol"]
            trade_type = signal["type"]
            risk_assessment = signal["risk_assessment"]
            
            logger.info(f"🚀 Ejecutando trade {trade_type} para {symbol}")
            
            # Calculate quantity based on position size
            current_price = await self.exchange.get_current_price(symbol)
            if not current_price:
                logger.error("❌ No se pudo obtener precio actual")
                return None
            
            # For BTC/USDT, calculate BTC quantity
            if trade_type == "BUY":
                quantity = risk_assessment["position_size_usdt"] / current_price
            else:
                # For sell, we need to check BTC balance
                balance = await self.exchange.get_account_balance()
                quantity = balance.get('BTC', 0) * 0.95  # Sell 95% to account for fees
            
            if quantity < 0.00001:  # Minimum BTC quantity
                logger.warning("⚠️ Cantidad muy pequeña para operar")
                return None
            
            # Execute market order
            order = await self.exchange.place_market_order(
                symbol=symbol,
                side=trade_type.lower(),
                amount=quantity
            )
            
            if order:
                # Create trade record
                trade_record = {
                    "id": order["id"],
                    "timestamp": datetime.utcnow().isoformat(),
                    "signal": signal,
                    "order": order,
                    "symbol": symbol,
                    "type": trade_type,
                    "quantity": quantity,
                    "price": current_price,
                    "value_usdt": quantity * current_price,
                    "status": "executed"
                }
                
                # Save trade record
                self.trades_history.append(trade_record)
                self.save_trade_to_file(trade_record)
                
                # Update position tracking
                if trade_type == "BUY":
                    self.position = "long"
                else:
                    self.position = None
                
                logger.info(f"✅ Trade ejecutado exitosamente: {order['id']}")
                return trade_record
            
        except Exception as e:
            logger.error(f"❌ Error ejecutando trade: {e}")
            return None
    
    def save_trade_to_file(self, trade: Dict):
        """Save trade to JSON file for auditing"""
        try:
            trades_file = Path(self.settings.TRADES_FILE)
            
            # Load existing trades
            trades = []
            if trades_file.exists():
                with open(trades_file, 'r') as f:
                    trades = json.load(f)
            
            # Add new trade
            trades.append(trade)
            
            # Keep only last 1000 trades
            if len(trades) > 1000:
                trades = trades[-1000:]
            
            # Save back to file
            with open(trades_file, 'w') as f:
                json.dump(trades, f, indent=2)
            
            logger.info(f"💾 Trade guardado en {trades_file}")
            
        except Exception as e:
            logger.error(f"❌ Error guardando trade: {e}")
    
    def load_trades_history(self):
        """Load trades history from file"""
        try:
            trades_file = Path(self.settings.TRADES_FILE)
            if trades_file.exists():
                with open(trades_file, 'r') as f:
                    self.trades_history = json.load(f)
                logger.info(f"📈 Cargado historial de {len(self.trades_history)} trades")
        except Exception as e:
            logger.error(f"❌ Error cargando historial de trades: {e}")
            self.trades_history = []
    
    async def get_portfolio_status(self) -> Dict:
        """Get current portfolio status"""
        try:
            balance = await self.exchange.get_account_balance()
            current_price = await self.exchange.get_current_price(self.strategy.symbol)
            
            btc_balance = balance.get('BTC', 0)
            usdt_balance = balance.get('USDT', 0)
            total_value = usdt_balance + (btc_balance * current_price if current_price else 0)
            
            return {
                "timestamp": datetime.utcnow().isoformat(),
                "balances": balance,
                "current_price": current_price,
                "total_value_usdt": total_value,
                "position": self.position,
                "active_orders": len(self.open_orders),
                "total_trades": len(self.trades_history),
                "auto_trading": self.auto_trading
            }
            
        except Exception as e:
            logger.error(f"❌ Error obteniendo estado del portfolio: {e}")
            return {"error": str(e)}
    
    def get_recent_trades(self, limit: int = 10) -> List[Dict]:
        """Get recent trades"""
        return self.trades_history[-limit:] if self.trades_history else []
    
    def get_trading_statistics(self) -> Dict:
        """Get trading statistics"""
        if not self.trades_history:
            return {"total_trades": 0}
        
        buy_trades = [t for t in self.trades_history if t["type"] == "BUY"]
        sell_trades = [t for t in self.trades_history if t["type"] == "SELL"]
        
        total_invested = sum(t["value_usdt"] for t in buy_trades)
        total_returns = sum(t["value_usdt"] for t in sell_trades)
        
        return {
            "total_trades": len(self.trades_history),
            "buy_trades": len(buy_trades),
            "sell_trades": len(sell_trades),
            "total_invested": total_invested,
            "total_returns": total_returns,
            "unrealized_pnl": total_returns - total_invested if sell_trades else 0,
            "win_rate": len(sell_trades) / len(buy_trades) if buy_trades else 0
        }
        
    def toggle_auto_trading(self) -> bool:
        """Toggle auto trading on/off"""
        self.auto_trading = not self.auto_trading
        logger.info(f"🔄 Auto trading {'activado' if self.auto_trading else 'desactivado'}")
        return self.auto_trading
