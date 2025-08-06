"""
Paper Trading Manager - Gestiona posiciones virtuales, SL, TP y P&L
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict

from app.core.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

@dataclass
class PaperPosition:
    """Representa una posición de paper trading"""
    id: str
    symbol: str
    side: str  # 'buy' o 'sell'
    entry_price: float
    quantity: float
    entry_time: str
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    status: str = "open"  # 'open', 'closed', 'stopped', 'profit_taken'
    exit_price: Optional[float] = None
    exit_time: Optional[str] = None
    pnl_usdt: float = 0.0
    pnl_percentage: float = 0.0
    fees_paid: float = 0.0

class PaperTradingManager:
    """Gestor completo de paper trading con SL/TP automático"""
    
    def __init__(self):
        self.settings = get_settings()
        self.positions: List[PaperPosition] = []
        self.balance_usdt = float(self.settings.PAPER_BALANCE_USDT)
        self.balance_btc = float(self.settings.PAPER_BALANCE_BTC)
        
        # Risk management settings - Load from configuration
        self.load_risk_settings()
        
    def load_risk_settings(self):
        """Load TP/SL settings from bot configuration"""
        try:
            config_file = Path("backend/config/bot_configuration.json")
            if config_file.exists():
                with open(config_file, 'r') as f:
                    config = json.load(f)
                    self.default_stop_loss_pct = config.get('stop_loss_percentage', 2.0)
                    self.default_take_profit_pct = config.get('take_profit_percentage', 4.0)
                    
                    # Store full risk settings
                    self.risk_settings = {
                        'stop_loss_percentage': self.default_stop_loss_pct,
                        'take_profit_percentage': self.default_take_profit_pct,
                        'max_positions': config.get('max_positions', 3),
                        'max_daily_trades': config.get('max_daily_trades', 50),
                        'cooldown_period': config.get('cooldown_period', 300)
                    }
                    
                    logger.info(f"📊 Risk settings loaded: SL={self.default_stop_loss_pct}% | TP={self.default_take_profit_pct}% | Max Positions={self.risk_settings['max_positions']}")
            else:
                # Fallback values
                self.default_stop_loss_pct = 2.0
                self.default_take_profit_pct = 4.0
                self.risk_settings = {
                    'stop_loss_percentage': 2.0,
                    'take_profit_percentage': 4.0,
                    'max_positions': 3,
                    'max_daily_trades': 50,
                    'cooldown_period': 300
                }
                logger.warning("⚠️ Config file not found, using default risk settings")
        except Exception as e:
            logger.error(f"❌ Error loading risk settings: {e}")
            self.default_stop_loss_pct = 2.0
            self.default_take_profit_pct = 4.0
        
        # Files for persistence
        self.positions_file = Path("backend/data/paper_positions.json")
        self.balance_file = Path("backend/data/paper_balance.json")
        self.trades_history_file = Path("backend/data/paper_trades_history.json")
        
        # Load existing data
        self._load_data()
        
        logger.info("Paper Trading Manager inicializado")
        logger.info(f"Balance inicial: {self.balance_usdt:.2f} USDT, {self.balance_btc:.6f} BTC")
    
    def _load_data(self):
        """Cargar datos persistentes"""
        try:
            # Load positions
            if self.positions_file.exists():
                with open(self.positions_file, 'r') as f:
                    positions_data = json.load(f)
                    self.positions = [PaperPosition(**pos) for pos in positions_data]
                    logger.info(f"Cargadas {len(self.positions)} posiciones")
            
            # Load balance
            if self.balance_file.exists():
                with open(self.balance_file, 'r') as f:
                    balance_data = json.load(f)
                    self.balance_usdt = balance_data.get('usdt', self.balance_usdt)
                    self.balance_btc = balance_data.get('btc', self.balance_btc)
                    
        except Exception as e:
            logger.error(f"Error cargando datos: {e}")
    
    def _save_data(self):
        """Guardar datos persistentes"""
        try:
            # Save positions
            self.positions_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.positions_file, 'w') as f:
                positions_data = [asdict(pos) for pos in self.positions]
                json.dump(positions_data, f, indent=2)
            
            # Save balance
            balance_data = {
                'usdt': self.balance_usdt,
                'btc': self.balance_btc,
                'last_update': datetime.utcnow().isoformat()
            }
            with open(self.balance_file, 'w') as f:
                json.dump(balance_data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error guardando datos: {e}")
    
    async def open_position(self, signal: Dict, current_price: float) -> Optional[Dict]:
        """Abrir una nueva posición de paper trading"""
        try:
            trade_type = signal["type"]  # "BUY" o "SELL"
            symbol = signal["symbol"]
            trade_amount_usdt = float(self.settings.TRADE_AMOUNT)
            
            # ⚠️ VERIFICAR LÍMITE DE POSICIONES MÁXIMAS
            open_positions = [pos for pos in self.positions if pos.status == "open"]
            max_positions = self.risk_settings.get("max_positions", 3)  # Default 3
            
            if len(open_positions) >= max_positions:
                logger.warning(f"🚫 LÍMITE DE POSICIONES ALCANZADO: {len(open_positions)}/{max_positions} posiciones abiertas")
                return {
                    "success": False,
                    "reason": "max_positions_reached",
                    "message": f"No se puede abrir nueva posición. Límite: {max_positions}, Abiertas: {len(open_positions)}",
                    "open_positions": len(open_positions),
                    "max_positions": max_positions
                }
            
            # Calculate Stop Loss and Take Profit
            if trade_type == "BUY":
                stop_loss = current_price * (1 - self.default_stop_loss_pct / 100)
                take_profit = current_price * (1 + self.default_take_profit_pct / 100)
                quantity = trade_amount_usdt / current_price
                
                # Check USDT balance
                if self.balance_usdt < trade_amount_usdt:
                    logger.warning(f"Balance insuficiente: {self.balance_usdt:.2f} USDT < {trade_amount_usdt:.2f} USDT")
                    return None
                
                # Update balance
                self.balance_usdt -= trade_amount_usdt
                
            else:  # SELL (Short position in paper trading)
                stop_loss = current_price * (1 + self.default_stop_loss_pct / 100)
                take_profit = current_price * (1 - self.default_take_profit_pct / 100)
                quantity = trade_amount_usdt / current_price  # Use USDT amount for SELL too
                
                # Check USDT balance (we use USDT for both BUY and SELL in paper trading)
                if self.balance_usdt < trade_amount_usdt:
                    logger.warning(f"Balance USDT insuficiente para SELL: {self.balance_usdt:.2f} USDT < {trade_amount_usdt:.2f} USDT")
                    return None
                
                # For SELL positions, we reserve USDT (like margin trading)
                self.balance_usdt -= trade_amount_usdt
            
            # Calculate fees and spread
            entry_fee = (quantity * current_price) * 0.001  # 0.1% fee
            spread_cost = (quantity * current_price) * 0.0005  # 0.05% spread simulation
            total_entry_cost = entry_fee + spread_cost
            
            # Deduct fees and spread immediately from balance
            if trade_type.lower() == "buy":
                self.balance_usdt -= total_entry_cost
            else:
                # For short positions, we need to account for borrowed BTC fees
                self.balance_usdt -= total_entry_cost
            
            # Create position
            position = PaperPosition(
                id=f"paper_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{len(self.positions)}",
                symbol=symbol,
                side=trade_type.lower(),
                entry_price=current_price,
                quantity=quantity,
                entry_time=datetime.utcnow().isoformat(),
                stop_loss=stop_loss,
                take_profit=take_profit,
                fees_paid=total_entry_cost  # Include both fees and spread
            )
            
            self.positions.append(position)
            self._save_data()
            
            logger.info(f"🔓 POSICIÓN ABIERTA: {trade_type} {quantity:.6f} {symbol} @ ${current_price:.4f}")
            logger.info(f"   SL: ${stop_loss:.4f} | TP: ${take_profit:.4f}")
            logger.info(f"   Balance: {self.balance_usdt:.2f} USDT, {self.balance_btc:.6f} BTC")
            
            return {
                "position_id": position.id,
                "action": "position_opened",
                "side": trade_type,
                "symbol": symbol,
                "quantity": quantity,
                "entry_price": current_price,
                "stop_loss": stop_loss,
                "take_profit": take_profit,
                "balance_usdt": self.balance_usdt,
                "balance_btc": self.balance_btc
            }
            
        except Exception as e:
            logger.error(f"Error abriendo posición: {e}")
            return None
    
    async def check_and_close_positions(self, current_price: float, symbol: str) -> List[Dict]:
        """Verificar si alguna posición debe cerrarse por SL o TP"""
        closed_positions = []
        
        for position in self.positions:
            if position.status != "open" or position.symbol != symbol:
                continue
            
            should_close = False
            close_reason = ""
            
            if position.side == "buy":
                # Long position
                if current_price <= position.stop_loss:
                    should_close = True
                    close_reason = "stop_loss"
                    position.status = "stopped"
                elif current_price >= position.take_profit:
                    should_close = True
                    close_reason = "take_profit"
                    position.status = "profit_taken"
            
            else:  # sell position
                # Short position
                if current_price >= position.stop_loss:
                    should_close = True
                    close_reason = "stop_loss"
                    position.status = "stopped"
                elif current_price <= position.take_profit:
                    should_close = True
                    close_reason = "take_profit"
                    position.status = "profit_taken"
            
            if should_close:
                close_result = await self._close_position(position, current_price, close_reason)
                if close_result:
                    closed_positions.append(close_result)
        
        if closed_positions:
            self._save_data()
        
        return closed_positions
    
    async def _close_position(self, position: PaperPosition, exit_price: float, reason: str) -> Optional[Dict]:
        """Cerrar una posición y calcular P&L"""
        try:
            position.exit_price = exit_price
            position.exit_time = datetime.utcnow().isoformat()
            position.status = "closed"  # IMPORTANTE: Marcar como cerrada
            
            # Calculate P&L
            if position.side == "buy":
                # Long position
                pnl_usdt = (exit_price - position.entry_price) * position.quantity
                self.balance_usdt += position.quantity * exit_price  # Convert BTC back to USDT
                self.balance_btc -= position.quantity if self.balance_btc >= position.quantity else 0
            else:
                # Short position
                pnl_usdt = (position.entry_price - exit_price) * position.quantity
                self.balance_btc += position.quantity  # Get BTC back
                self.balance_usdt -= position.quantity * exit_price if self.balance_usdt >= position.quantity * exit_price else 0
            
            # Apply fees and spread on exit
            exit_fee = (position.quantity * exit_price) * 0.001  # 0.1% fee
            exit_spread = (position.quantity * exit_price) * 0.0005  # 0.05% spread
            total_exit_cost = exit_fee + exit_spread
            
            # Deduct total exit costs from PnL
            pnl_usdt -= (position.fees_paid + total_exit_cost)
            
            # Also deduct exit costs from balance
            if position.side == "buy":
                self.balance_usdt -= total_exit_cost
            else:
                self.balance_usdt -= total_exit_cost
            
            position.pnl_usdt = pnl_usdt
            position.pnl_percentage = (pnl_usdt / (position.quantity * position.entry_price)) * 100
            position.fees_paid += total_exit_cost  # Total fees including spread
            
            # Save to history
            self._save_trade_to_history(position)
            
            # Save updated positions and balance
            self._save_data()
            
            logger.info(f"🔒 POSICIÓN CERRADA ({reason.upper()}): {position.side.upper()} {position.symbol}")
            logger.info(f"   Entrada: ${position.entry_price:.4f} | Salida: ${exit_price:.4f}")
            logger.info(f"   P&L: ${pnl_usdt:.2f} USDT ({position.pnl_percentage:.2f}%)")
            logger.info(f"   Fees Totales: ${position.fees_paid:.2f} USDT (entrada + salida + spread)")
            logger.info(f"   Balance: {self.balance_usdt:.2f} USDT, {self.balance_btc:.6f} BTC")
            
            return {
                "position_id": position.id,
                "action": "position_closed",
                "reason": reason,
                "side": position.side,
                "symbol": position.symbol,
                "entry_price": position.entry_price,
                "exit_price": exit_price,
                "pnl_usdt": pnl_usdt,
                "pnl_percentage": position.pnl_percentage,
                "total_fees": position.fees_paid,
                "fees_breakdown": {
                    "entry_fee": (position.quantity * position.entry_price) * 0.001,
                    "entry_spread": (position.quantity * position.entry_price) * 0.0005,
                    "exit_fee": exit_fee,
                    "exit_spread": exit_spread
                },
                "balance_usdt": self.balance_usdt,
                "balance_btc": self.balance_btc
            }
            
        except Exception as e:
            logger.error(f"Error cerrando posición: {e}")
            return None
    
    def _save_trade_to_history(self, position: PaperPosition):
        """Guardar operación completada al historial"""
        try:
            self.trades_history_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Load existing history
            history = []
            if self.trades_history_file.exists():
                with open(self.trades_history_file, 'r') as f:
                    history = json.load(f)
            
            # Add new trade
            history.append(asdict(position))
            
            # Save updated history
            with open(self.trades_history_file, 'w') as f:
                json.dump(history, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error guardando al historial: {e}")
    
    def get_positions_summary(self) -> Dict:
        """Obtener resumen detallado de posiciones"""
        open_positions = [pos for pos in self.positions if pos.status == "open"]
        closed_positions = [pos for pos in self.positions if pos.status != "open"]
        
        return {
            "total_positions": len(self.positions),
            "open_positions": len(open_positions),
            "closed_positions": len(closed_positions),
            "max_positions_allowed": self.risk_settings.get("max_positions", 3),
            "positions_by_status": {
                "open": len([p for p in self.positions if p.status == "open"]),
                "closed": len([p for p in self.positions if p.status == "closed"]),
                "stopped": len([p for p in self.positions if p.status == "stopped"]),
                "profit_taken": len([p for p in self.positions if p.status == "profit_taken"]),
            },
            "recent_positions": [
                {
                    "id": pos.id,
                    "status": pos.status,
                    "side": pos.side,
                    "entry_price": pos.entry_price,
                    "entry_time": pos.entry_time
                }
                for pos in sorted(self.positions, key=lambda x: x.entry_time, reverse=True)[:10]
            ]
        }

    def cleanup_duplicate_positions(self) -> Dict:
        """Limpiar posiciones duplicadas o inconsistentes"""
        original_count = len(self.positions)
        
        # Eliminar posiciones duplicadas por ID
        seen_ids = set()
        unique_positions = []
        
        for position in self.positions:
            if position.id not in seen_ids:
                seen_ids.add(position.id)
                unique_positions.append(position)
        
        self.positions = unique_positions
        duplicates_removed = original_count - len(self.positions)
        
        # Guardar cambios si hubo duplicados
        if duplicates_removed > 0:
            self._save_data()
            logger.info(f"🧹 Limpieza completada: {duplicates_removed} posiciones duplicadas eliminadas")
        
        return {
            "original_count": original_count,
            "final_count": len(self.positions),
            "duplicates_removed": duplicates_removed,
            "summary": self.get_positions_summary()
        }
        """Obtener resumen del portafolio"""
        open_positions = [pos for pos in self.positions if pos.status == "open"]
        total_invested = sum(pos.quantity * pos.entry_price for pos in open_positions)
        
        return {
            "balance_usdt": self.balance_usdt,
            "balance_btc": self.balance_btc,
            "open_positions": len(open_positions),
            "total_invested_usdt": total_invested,
            "total_portfolio_value": self.balance_usdt + total_invested,
            "positions": [asdict(pos) for pos in open_positions]
        }

    async def close_position_manually(self, position_id: str, current_price: float) -> Optional[Dict]:
        """Close a position manually at current market price"""
        try:
            # Find the position
            position_to_close = None
            for position in self.positions:
                if position.id == position_id and position.status == "open":
                    position_to_close = position
                    break
            
            if not position_to_close:
                logger.warning(f"⚠️ Position {position_id} not found or already closed")
                return None
            
            # Close the position with "manual_close" reason
            result = await self._close_position(position_to_close, current_price, "manual_close")
            
            if result:
                logger.info(f"✅ Position {position_id} closed manually at ${current_price:.4f}")
                
            return result
            
        except Exception as e:
            logger.error(f"❌ Error closing position manually: {e}")
            return None

    def get_open_positions_for_manual_close(self) -> List[Dict]:
        """Get all open positions formatted for manual closing interface"""
        try:
            open_positions = []
            for position in self.positions:
                if position.status == "open":
                    position_data = {
                        "id": position.id,
                        "symbol": position.symbol,
                        "side": position.side,
                        "quantity": position.quantity,
                        "entry_price": position.entry_price,
                        "entry_time": position.entry_time,
                        "stop_loss": position.stop_loss,
                        "take_profit": position.take_profit,
                        "current_pnl_usdt": position.pnl_usdt,
                        "current_pnl_percentage": position.pnl_percentage
                    }
                    open_positions.append(position_data)
            
            return open_positions
            
        except Exception as e:
            logger.error(f"❌ Error getting open positions: {e}")
            return []
