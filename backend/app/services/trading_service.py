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
from app.services.paper_trading_manager import PaperTradingManager
from app.core.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

class TradingService:
    """Main trading service that coordinates strategy and execution"""
    
    def __init__(self, exchange_service: BinanceService, strategy: EMACrossStrategy):
        self.exchange = exchange_service
        self.strategy = strategy
        self.settings = get_settings()

        # Initialize Paper Trading Manager
        self.paper_manager = PaperTradingManager()

        # Trading state
        self.active = False
        self.auto_trading = self.settings.AUTO_TRADING_ENABLED
        self.position = None  # Current position: None, 'long', 'short'
        self.open_orders = []

        # Risk management
        self.max_position_size = self.settings.TRADE_AMOUNT

        # Dynamic configuration - will be loaded from bot configuration
        self.max_open_positions = self.settings.MAX_OPEN_POSITIONS  # Fallback default
        self.confidence_threshold = 0.3  # Default fallback (30%)

        # Load dynamic configuration
        self._load_bot_configuration()

        # Trade history
        self.trades_history = []
        self.load_trades_history()

        logger.info("Trading Service inicializado")
    
    def _load_bot_configuration(self):
        """Load dynamic configuration from bot configuration file"""
        try:
            from routers.configuration import current_config

            # Update max positions from bot configuration
            if hasattr(current_config, 'max_positions'):
                self.max_open_positions = current_config.max_positions
                logger.info(f"🔄 Max positions actualizado desde configuración: {self.max_open_positions}")
            else:
                logger.warning("⚠️ max_positions no encontrado en configuración, usando valor por defecto")

            # Update confidence threshold from bot configuration
            if hasattr(current_config, 'confidence_threshold'):
                # Puede venir como int (30) o float (30.0), normalizar a 0.3
                raw = current_config.confidence_threshold
                if raw > 1:
                    self.confidence_threshold = float(raw) / 100.0
                else:
                    self.confidence_threshold = float(raw)
                logger.info(f"🔄 Umbral de confianza actualizado desde configuración: {self.confidence_threshold}")
            else:
                logger.warning("⚠️ confidence_threshold no encontrado en configuración, usando valor por defecto")

        except Exception as e:
            logger.warning(f"⚠️ No se pudo cargar configuración dinámica: {e}, usando valores por defecto")
    
    def update_configuration(self, config: Dict):
        """Update trading configuration dynamically"""
        try:
            if 'max_positions' in config:
                old_value = self.max_open_positions
                self.max_open_positions = config['max_positions']
                logger.info(f"🔄 Max positions actualizado: {old_value} → {self.max_open_positions}")

            if 'trade_amount' in config:
                self.max_position_size = config['trade_amount']
                logger.info(f"🔄 Tamaño de posición actualizado: {self.max_position_size}")

            if 'confidence_threshold' in config:
                raw = config['confidence_threshold']
                if raw > 1:
                    self.confidence_threshold = float(raw) / 100.0
                else:
                    self.confidence_threshold = float(raw)
                logger.info(f"🔄 Umbral de confianza actualizado: {self.confidence_threshold}")

        except Exception as e:
            logger.error(f"Error actualizando configuración: {e}")
    
    def is_active(self) -> bool:
        """Check if trading service is active"""
        return self.active and self.exchange.is_connected()
    
    async def start(self):
        """Start trading service"""
        self.active = True
        logger.info("Trading Service iniciado")
    
    async def stop(self):
        """Stop trading service"""
        self.active = False
        logger.info("Trading Service detenido")
    
    async def check_signals(self) -> Optional[Dict]:
        """Check for new trading signals"""
        if not self.is_active():
            return None
        
        try:
            # Get market data (más datos para EMAs precisas)
            klines = await self.exchange.get_klines(
                symbol=self.strategy.symbol,
                timeframe=self.strategy.timeframe,
                limit=200  # Más datos para cálculos precisos
            )
            
            if not klines:
                return None
            
            # Calculate EMAs
            ema_data = self.strategy.calculate_emas(klines)
            
            # Save EMA data for debugging/monitoring
            self.strategy.last_ema_data = ema_data
            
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
            logger.error(f"Error verificando señales: {e}")
            return None
    
    async def assess_trade_risk(self, signal: Dict) -> Dict:
        """Assess risk for a potential trade"""
        try:
            # Refresh configuration before risk assessment
            self._load_bot_configuration()

            # Get account balance
            balance = await self.exchange.get_account_balance()
            usdt_balance = balance.get('USDT', 0)

            # Calculate position size
            position_size = min(self.max_position_size, usdt_balance * 0.1)  # Max 10% of balance

            # Check if we have enough balance
            sufficient_balance = usdt_balance >= position_size

            # Check position limits - Use both open_orders and paper_manager positions
            current_open_positions = len(self.paper_manager.get_open_positions())
            current_open_orders = len(self.open_orders)
            total_open_positions = max(current_open_positions, current_open_orders)

            within_limits = total_open_positions < self.max_open_positions

            # Log position status for debugging
            logger.info(f"🔍 Validación de posiciones: {total_open_positions}/{self.max_open_positions} (Paper: {current_open_positions}, Orders: {current_open_orders})")

            # Usar el umbral de confianza dinámico
            threshold = self.confidence_threshold
            risk_level = "low"
            if signal['confidence'] < threshold:
                risk_level = "high"
            elif signal['confidence'] < (threshold + 0.2):
                risk_level = "medium"

            return {
                "position_size_usdt": position_size,
                "available_balance": usdt_balance,
                "sufficient_balance": sufficient_balance,
                "within_position_limits": within_limits,
                "current_positions": total_open_positions,
                "max_positions": self.max_open_positions,
                "risk_level": risk_level,
                "can_trade": sufficient_balance and within_limits and signal['confidence'] >= threshold,
                "recommendation": "EXECUTE" if sufficient_balance and within_limits and signal['confidence'] >= threshold else "SKIP"
            }

        except Exception as e:
            logger.error(f"Error evaluando riesgo: {e}")
            return {"can_trade": False, "error": str(e)}
    
    async def execute_trade(self, signal: Dict) -> Optional[Dict]:
        """Execute a trade based on signal - Paper Trading Mode"""
        if not signal or not signal.get("risk_assessment", {}).get("can_trade", False):
            logger.warning("Trade no ejecutado - No cumple criterios de riesgo")
            return None
        
        try:
            symbol = signal["symbol"]
            trade_type = signal["type"]
            
            logger.info(f"🔄 Ejecutando {trade_type} para {symbol} en PAPER TRADING")
            
            # Get current market price
            current_price = await self.exchange.get_current_price(symbol)
            if not current_price:
                logger.error("No se pudo obtener precio actual")
                return None
            
            # Use Paper Trading Manager for execution
            if self.settings.PAPER_TRADING_MODE:
                result = await self.paper_manager.open_position(signal, current_price)
                
                if result:
                    # Create trade record compatible with existing system
                    trade_record = {
                        "id": result["position_id"],
                        "timestamp": datetime.utcnow().isoformat(),
                        "signal": signal,
                        "symbol": symbol,
                        "type": trade_type,
                        "quantity": result["quantity"],
                        "price": current_price,
                        "value_usdt": result["quantity"] * current_price,
                        "status": "executed",
                        "paper_trading": True,
                        "stop_loss": result["stop_loss"],
                        "take_profit": result["take_profit"],
                        "balance_usdt": result["balance_usdt"],
                        "balance_btc": result["balance_btc"]
                    }
                    
                    # Save trade record
                    self.trades_history.append(trade_record)
                    self.save_trade_to_file(trade_record)
                    
                    logger.info(f"✅ PAPER TRADE ejecutado: {result['position_id']}")
                    return trade_record
                
            else:
                # Real trading logic (existing code)
                logger.warning("⚠️ REAL TRADING no implementado por seguridad")
                return None
            
        except Exception as e:
            logger.error(f"Error ejecutando trade: {e}")
            return None
    
    async def monitor_positions(self, symbol: str) -> List[Dict]:
        """Monitor open positions and execute SL/TP"""
        if not self.settings.PAPER_TRADING_MODE:
            return []
        
        try:
            # Get current price
            current_price = await self.exchange.get_current_price(symbol)
            if not current_price:
                return []
            
            # Check positions for SL/TP triggers
            closed_positions = await self.paper_manager.check_and_close_positions(current_price, symbol)
            
            if closed_positions:
                logger.info(f"💰 {len(closed_positions)} posiciones cerradas automáticamente")
                
                # Add closed positions to trade history
                for pos in closed_positions:
                    trade_record = {
                        "id": pos["position_id"],
                        "timestamp": datetime.utcnow().isoformat(),
                        "symbol": pos["symbol"],
                        "type": f"CLOSE_{pos['side'].upper()}",
                        "action": pos["reason"].upper(),
                        "price": pos["exit_price"],
                        "pnl_usdt": pos["pnl_usdt"],
                        "pnl_percentage": pos["pnl_percentage"],
                        "status": "closed",
                        "paper_trading": True
                    }
                    self.trades_history.append(trade_record)
                    self.save_trade_to_file(trade_record)
            
            return closed_positions
            
        except Exception as e:
            logger.error(f"Error monitoreando posiciones: {e}")
            return []
    
    def get_portfolio_status(self) -> Dict:
        """Get current portfolio status"""
        if self.settings.PAPER_TRADING_MODE:
            return self.paper_manager.get_portfolio_summary()
        else:
            return {"error": "Portfolio status only available in paper trading mode"}
    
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
            logger.error(f"Error guardando trade: {e}")
    
    def load_trades_history(self):
        """Load trades history from file"""
        try:
            trades_file = Path(self.settings.TRADES_FILE)
            if trades_file.exists():
                with open(trades_file, 'r') as f:
                    self.trades_history = json.load(f)
                logger.info(f"Cargado historial de {len(self.trades_history)} trades")
        except Exception as e:
            logger.error(f"Error cargando historial de trades: {e}")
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
            logger.error(f"Error obteniendo estado del portfolio: {e}")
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
        logger.info(f"Auto trading {'activado' if self.auto_trading else 'desactivado'}")
        return self.auto_trading
    
    # ===== MÉTODOS PARA MANEJO DE POSICIONES =====
    
    def get_open_positions(self) -> List[Dict]:
        """Obtener todas las posiciones abiertas"""
        try:
            return self.paper_manager.get_open_positions()
        except Exception as e:
            logger.error(f"Error obteniendo posiciones abiertas: {e}")
            return []
    
    def get_closed_positions(self, limit: int = 50) -> List[Dict]:
        """Obtener posiciones cerradas"""
        try:
            return self.paper_manager.get_closed_positions(limit)
        except Exception as e:
            logger.error(f"Error obteniendo posiciones cerradas: {e}")
            return []
    
    def close_position_manually(self, position_id: str, current_price: float) -> Dict:
        """Cerrar una posición manualmente"""
        try:
            result = self.paper_manager.close_position_manually(position_id, current_price)
            
            if result["success"]:
                # Agregar a historial de trades
                trade_record = {
                    "id": f"manual_close_{position_id}_{int(datetime.now().timestamp())}",
                    "symbol": "BTCUSDT",
                    "type": "MANUAL_CLOSE",
                    "side": "sell" if result["position"]["side"] == "buy" else "buy",
                    "quantity": result["position"]["quantity"],
                    "price": current_price,
                    "value_usdt": result["position"]["quantity"] * current_price,
                    "timestamp": datetime.utcnow().isoformat(),
                    "pnl_usdt": result["position"]["pnl_usdt"],
                    "total_fees": result["position"]["total_fees"],
                    "position_id": position_id,
                    "close_reason": "manual"
                }
                
                self.trades_history.append(trade_record)
                self.save_trade_to_file(trade_record)
                
                logger.info(f"✅ Posición {position_id} cerrada manualmente - P&L: {result['position']['pnl_usdt']:.2f} USDT")
            
            return result
            
        except Exception as e:
            logger.error(f"Error cerrando posición {position_id}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
