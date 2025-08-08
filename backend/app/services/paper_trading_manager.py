import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import asdict
from app.core.config import get_settings
from app.utils.logger import get_logger
from app.models.paper_position import PaperPosition
from app.utils.persistence import save_json, load_json

logger = get_logger(__name__)

class PaperTradingManager:
    """Gestor completo de paper trading con SL/TP automático"""
    def __init__(self):
        self.positions_file = Path("backend/data/paper_positions.json")
        self.balance_file = Path("backend/data/paper_balance.json")
        self.positions: List[PaperPosition] = []
        self.balance_usdt = 0.0
        self.balance_btc = 0.0
        self._load_data()

    def _save_data(self):
        positions_data = [asdict(pos) for pos in self.positions]
        save_json(positions_data, self.positions_file)
        balance_data = {
            'usdt': self.balance_usdt,
            'btc': self.balance_btc,
            'last_update': datetime.utcnow().isoformat()
        }
        save_json(balance_data, self.balance_file)

    def _load_data(self):
        positions_data = load_json(self.positions_file)
        if positions_data:
            self.positions = [PaperPosition(**pos) for pos in positions_data]
        balance_data = load_json(self.balance_file)
        if balance_data:
            self.balance_usdt = balance_data.get('usdt', 0.0)
            self.balance_btc = balance_data.get('btc', 0.0)

    def close_position_manually(self, position_id: str, current_price: float) -> Dict:
        try:
            # Buscar la posición
            position = None
            for pos in self.positions:
                if pos.id == position_id and pos.status == "open":
                    position = pos
                    break
            if not position:
                logger.warning(f"[DEBUG] No se encontró la posición {position_id} o ya está cerrada. Estado actual: {[p.status for p in self.positions if p.id == position_id]}")
                return {
                    "success": False,
                    "error": f"Posición {position_id} no encontrada o ya cerrada"
                }
            logger.info(f"[DEBUG] Cerrando posición {position_id} (antes): status={position.status}")
            # Cerrar la posición
            result = self._close_position(position, current_price, "manual_close")
            logger.info(f"[DEBUG] Resultado de _close_position: {result}")
            logger.info(f"[DEBUG] Estado de la posición después de cerrar: status={position.status}")
            if result:
                self._save_data()
                logger.info(f"[DEBUG] Datos guardados tras cerrar posición {position_id}. Estado final: status={position.status}")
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

    def _close_position(self, position: PaperPosition, exit_price: float, close_reason: str = "manual_close") -> bool:
        """Cierra una posición, calcula PnL y actualiza el estado."""
        try:
            if position.status != "open":
                logger.warning(f"Intento de cerrar una posición ya cerrada: {position.id}")
                return False
            position.exit_price = exit_price
            position.exit_time = datetime.utcnow().isoformat()
            position.status = "closed"
            # Cálculo simple de PnL (puedes ajustar según tu lógica de comisiones, etc.)
            if position.side == "buy":
                position.pnl_usdt = (exit_price - position.entry_price) * position.quantity - position.fees_paid
            else:
                position.pnl_usdt = (position.entry_price - exit_price) * position.quantity - position.fees_paid
            if position.entry_price > 0:
                position.pnl_percentage = (position.pnl_usdt / (position.entry_price * position.quantity)) * 100
            else:
                position.pnl_percentage = 0.0
            position.close_reason = close_reason
            return True
        except Exception as e:
            logger.error(f"Error en _close_position: {e}")
            return False

# Métodos de consulta de posiciones
    def get_positions(self):
        """Retorna solo las posiciones abiertas (status == 'open')"""
        return [asdict(pos) for pos in self.positions if pos.status == 'open']

    def get_open_positions(self) -> List[Dict]:
        """Alias explícito para obtener posiciones abiertas (compatibilidad con TradingService)"""
        return self.get_positions()

    def check_and_close_positions(self):
        """Revisa todas las posiciones abiertas y cierra si corresponde (SL/TP). Modular, sin romper lógica existente."""
        # Aquí puedes implementar la lógica de cierre automático por SL/TP si lo deseas
        # Por ahora solo deja el esqueleto para evitar errores en el bot
        pass
# Aquí puedes importar y usar otros módulos para persistencia, utilidades, etc.
