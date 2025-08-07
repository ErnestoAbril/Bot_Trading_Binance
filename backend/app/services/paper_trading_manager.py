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
    # Porcentajes específicos con los que se abrió esta posición
    stop_loss_percentage: float = 0.0
    take_profit_percentage: float = 0.0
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
        
        # Risk management settings - will be loaded from bot configuration
        self.default_stop_loss_pct = 2.0  # Fallback default
        self.default_take_profit_pct = 4.0  # Fallback default
        
        # Load dynamic configuration
        self._load_bot_configuration()
        
        # Files for persistence
        self.positions_file = Path("backend/data/paper_positions.json")
        self.balance_file = Path("backend/data/paper_balance.json")
        self.trades_history_file = Path("backend/data/paper_trades_history.json")
        
        # Load existing data
        self._load_data()
        
        logger.info("Paper Trading Manager inicializado")
        logger.info(f"Balance inicial: {self.balance_usdt:.2f} USDT, {self.balance_btc:.6f} BTC")
        logger.info(f"Risk Management: SL {self.default_stop_loss_pct}% | TP {self.default_take_profit_pct}%")
    
    def _load_data(self):
        """Cargar datos persistentes"""
        try:
            # Load positions
            if self.positions_file.exists():
                with open(self.positions_file, 'r') as f:
                    positions_data = json.load(f)
                    
                    # Migrar datos existentes para incluir nuevos campos
                    for pos_data in positions_data:
                        # Agregar campos faltantes para compatibilidad hacia atrás
                        if 'stop_loss_percentage' not in pos_data:
                            pos_data['stop_loss_percentage'] = 2.0  # Valor por defecto histórico
                        if 'take_profit_percentage' not in pos_data:
                            pos_data['take_profit_percentage'] = 4.0  # Valor por defecto histórico
                    
                    self.positions = [PaperPosition(**pos) for pos in positions_data]
                    logger.info(f"Cargadas {len(self.positions)} posiciones (migradas si necesario)")
            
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
    
    def _load_bot_configuration(self):
        """Load dynamic configuration from bot configuration file"""
        try:
            from routers.configuration import current_config
            
            # Update SL/TP percentages from bot configuration
            if hasattr(current_config, 'stop_loss_percentage'):
                self.default_stop_loss_pct = current_config.stop_loss_percentage
                logger.info(f"🔄 Stop Loss actualizado desde configuración: {self.default_stop_loss_pct}%")
            
            if hasattr(current_config, 'take_profit_percentage'):
                self.default_take_profit_pct = current_config.take_profit_percentage
                logger.info(f"🔄 Take Profit actualizado desde configuración: {self.default_take_profit_pct}%")
                
        except Exception as e:
            logger.warning(f"⚠️ No se pudo cargar configuración SL/TP dinámica: {e}, usando valores por defecto")
    
    def update_configuration(self, config: Dict):
        """Update risk management configuration dynamically"""
        try:
            if 'stop_loss_percentage' in config:
                old_value = self.default_stop_loss_pct
                self.default_stop_loss_pct = config['stop_loss_percentage']
                logger.info(f"🔄 Stop Loss actualizado: {old_value}% → {self.default_stop_loss_pct}%")
                
            if 'take_profit_percentage' in config:
                old_value = self.default_take_profit_pct
                self.default_take_profit_pct = config['take_profit_percentage']
                logger.info(f"🔄 Take Profit actualizado: {old_value}% → {self.default_take_profit_pct}%")
                
        except Exception as e:
            logger.error(f"Error actualizando configuración SL/TP: {e}")
    
    async def open_position(self, signal: Dict, current_price: float) -> Optional[Dict]:
        """Abrir una nueva posición de paper trading"""
        try:
            # Refresh configuration before opening position
            self._load_bot_configuration()
            
            trade_type = signal["type"]  # "BUY" o "SELL"
            symbol = signal["symbol"]
            trade_amount_usdt = float(self.settings.TRADE_AMOUNT)
            
            # Calculate Stop Loss and Take Profit using current configuration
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
                
            else:  # SELL
                stop_loss = current_price * (1 + self.default_stop_loss_pct / 100)
                take_profit = current_price * (1 - self.default_take_profit_pct / 100)
                quantity = self.balance_btc * 0.95  # Use 95% of BTC balance
                
                # Check BTC balance
                if self.balance_btc < quantity:
                    logger.warning(f"Balance BTC insuficiente: {self.balance_btc:.6f} BTC < {quantity:.6f} BTC")
                    return None
                
                # Update balance
                self.balance_btc -= quantity
                self.balance_usdt += quantity * current_price
            
            # Calculate fees
            fee_cost = (quantity * current_price) * 0.001  # 0.1% fee
            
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
                # Guardar los porcentajes específicos con los que se abrió esta posición
                stop_loss_percentage=self.default_stop_loss_pct,
                take_profit_percentage=self.default_take_profit_pct,
                fees_paid=fee_cost
            )
            
            self.positions.append(position)
            self._save_data()
            
            logger.info(f"🔓 POSICIÓN ABIERTA: {trade_type} {quantity:.6f} {symbol} @ ${current_price:.4f}")
            logger.info(f"   SL: ${stop_loss:.4f} ({self.default_stop_loss_pct}%) | TP: ${take_profit:.4f} ({self.default_take_profit_pct}%)")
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
                "stop_loss_percentage": self.default_stop_loss_pct,
                "take_profit_percentage": self.default_take_profit_pct,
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
            
            # Apply fees
            exit_fee = (position.quantity * exit_price) * 0.001
            pnl_usdt -= (position.fees_paid + exit_fee)
            
            position.pnl_usdt = pnl_usdt
            position.pnl_percentage = (pnl_usdt / (position.quantity * position.entry_price)) * 100
            position.fees_paid += exit_fee
            
            # Save to history
            self._save_trade_to_history(position)
            
            logger.info(f"🔒 POSICIÓN CERRADA ({reason.upper()}): {position.side.upper()} {position.symbol}")
            logger.info(f"   Entrada: ${position.entry_price:.4f} | Salida: ${exit_price:.4f}")
            logger.info(f"   P&L: ${pnl_usdt:.2f} USDT ({position.pnl_percentage:.2f}%)")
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
    
    def get_portfolio_summary(self) -> Dict:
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
    
    # ===== MÉTODOS PARA FRONTEND =====
    
    def get_open_positions(self) -> List[Dict]:
        """Obtener todas las posiciones abiertas para el frontend"""
        try:
            open_positions = [pos for pos in self.positions if pos.status == "open"]
            return [asdict(pos) for pos in open_positions]
        except Exception as e:
            logger.error(f"Error obteniendo posiciones abiertas: {e}")
            return []
    
    def get_closed_positions(self, limit: int = 50) -> List[Dict]:
        """Obtener posiciones cerradas para el frontend"""
        try:
            closed_positions = [pos for pos in self.positions if pos.status != "open"]
            # Ordenar por fecha de cierre (más recientes primero)
            closed_positions.sort(key=lambda x: x.exit_time or x.entry_time, reverse=True)
            return [asdict(pos) for pos in closed_positions[:limit]]
        except Exception as e:
            logger.error(f"Error obteniendo posiciones cerradas: {e}")
            return []
    
    def close_position_manually(self, position_id: str, current_price: float) -> Dict:
        """Cerrar una posición manualmente desde el frontend"""
        try:
            # Buscar la posición
            position = None
            for pos in self.positions:
                if pos.id == position_id and pos.status == "open":
                    position = pos
                    break
            
            if not position:
                return {
                    "success": False,
                    "error": f"Posición {position_id} no encontrada o ya cerrada"
                }
            
            # Cerrar la posición
            result = self._close_position(position, current_price, "manual_close")
            
            if result:
                self._save_data()
                return {
                    "success": True,
                    "position": {
                        "id": position.id,
                        "side": position.side,
                        "symbol": position.symbol,
                        "entry_price": position.entry_price,
                        "exit_price": current_price,
                        "quantity": position.quantity,
                        "pnl_usdt": position.pnl_usdt,
                        "pnl_percentage": position.pnl_percentage,
                        "total_fees": position.fees_paid,
                        "exit_time": position.exit_time,
                        "close_reason": "manual"
                    }
                }
            else:
                return {
                    "success": False,
                    "error": "Error cerrando la posición"
                }
                
        except Exception as e:
            logger.error(f"Error cerrando posición manualmente {position_id}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
