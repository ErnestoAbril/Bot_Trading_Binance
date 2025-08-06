"""
Binance API service for market data and trading operations
"""

import ccxt.async_support as ccxt
import asyncio
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from app.core.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

class BinanceService:
    """Service for interacting with Binance API"""
    
    def __init__(self):
        self.settings = get_settings()
        self.exchange = None
        self.connected = False
        self.paper_balance = {
            'USDT': self.settings.PAPER_BALANCE_USDT,
            'BTC': self.settings.PAPER_BALANCE_BTC
        }
        
    async def initialize(self):
        """Initialize Binance connection - ALWAYS use mainnet for real data"""
        try:
            # SIEMPRE conectar a mainnet para datos reales
            logger.info("Conectando a Binance Mainnet para datos reales...")
            
            # Si no hay credenciales, crear exchange solo para datos públicos
            if not self.settings.BINANCE_API_KEY or not self.settings.BINANCE_SECRET_KEY:
                logger.info("Modo solo datos publicos - No hay credenciales API")
                self.exchange = ccxt.binance({
                    'enableRateLimit': True,
                })
            else:
                # Con credenciales para acceso completo
                self.exchange = ccxt.binance({
                    'apiKey': self.settings.BINANCE_API_KEY,
                    'secret': self.settings.BINANCE_SECRET_KEY,
                    'sandbox': False,  # Mainnet
                    'enableRateLimit': True,
                })
            
            # Cargar mercados (esto funciona sin credenciales)
            await self.exchange.load_markets()
            
            # Solo verificar balance si tenemos credenciales Y trading real está habilitado
            if (self.settings.BINANCE_API_KEY and 
                self.settings.BINANCE_SECRET_KEY and 
                self.settings.REAL_TRADING_ENABLED):
                logger.info("Verificando credenciales de Binance...")
                balance = await self.exchange.fetch_balance()
                logger.info(f"Conectado a Binance Mainnet. Balance USDT: {balance.get('USDT', {}).get('free', 0)}")
            else:
                logger.info("Modo Paper Trading - Usando balance virtual")
                
            self.connected = True
            logger.info("Binance Service inicializado correctamente")
            
        except Exception as e:
            logger.error(f"Error conectando con Binance: {e}")
            self.connected = False
            raise
    
    def is_connected(self) -> bool:
        """Check if connected to Binance"""
        return self.connected and self.exchange is not None
    
    async def get_klines(self, symbol: str, timeframe: str = "1m", limit: int = 100) -> List[List]:
        """Get historical klines/candlestick data"""
        try:
            if not self.is_connected():
                raise Exception("Not connected to Binance")
            
            ohlcv = await self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            return ohlcv
            
        except Exception as e:
            logger.error(f"Error obteniendo klines para {symbol}: {e}")
            return []
    
    async def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price for a symbol"""
        try:
            if not self.is_connected():
                return None
            
            ticker = await self.exchange.fetch_ticker(symbol)
            return float(ticker['last'])
            
        except Exception as e:
            logger.error(f"Error obteniendo precio para {symbol}: {e}")
            return None
    
    async def get_account_balance(self) -> Dict[str, float]:
        """Get account balance - Paper trading o real según configuración"""
        try:
            # Si está en modo paper trading, devolver balance virtual
            if self.settings.PAPER_TRADING_MODE:
                current_price = await self.get_current_price(self.settings.DEFAULT_SYMBOL)
                total_value = self.paper_balance['USDT']
                if current_price:
                    total_value += self.paper_balance['BTC'] * current_price
                
                return {
                    'USDT': self.paper_balance['USDT'],
                    'BTC': self.paper_balance['BTC'],
                    'total_usdt': total_value,
                    'mode': 'paper_trading'
                }
            
            # Si tiene credenciales y trading real está habilitado
            if (self.settings.BINANCE_API_KEY and 
                self.settings.BINANCE_SECRET_KEY and 
                self.settings.REAL_TRADING_ENABLED and 
                self.is_connected()):
                
                balance = await self.exchange.fetch_balance()
                return {
                    'USDT': float(balance.get('USDT', {}).get('free', 0)),
                    'BTC': float(balance.get('BTC', {}).get('free', 0)),
                    'total_usdt': float(balance.get('total', {}).get('USDT', 0)),
                    'mode': 'real_trading'
                }
            
            # Sin credenciales o trading real deshabilitado
            return {
                'USDT': 0,
                'BTC': 0,
                'total_usdt': 0,
                'mode': 'data_only'
            }
            
        except Exception as e:
            logger.error(f"Error obteniendo balance: {e}")
            return {
                'USDT': self.paper_balance['USDT'],
                'BTC': self.paper_balance['BTC'],
                'total_usdt': self.paper_balance['USDT'],
                'mode': 'error_fallback'
            }
    
    async def place_market_order(self, symbol: str, side: str, amount: float) -> Optional[Dict]:
        """Place a market order - Paper Trading or Real Trading"""
        try:
            if not self.is_connected():
                raise Exception("Not connected to Binance")
            
            # Check if we're in paper trading mode
            from app.core.config import get_settings
            settings = get_settings()
            
            if settings.PAPER_TRADING_MODE:
                return await self._place_paper_market_order(symbol, side, amount)
            else:
                return await self._place_real_market_order(symbol, side, amount)
            
        except Exception as e:
            logger.error(f"Error colocando orden: {e}")
            return None
    
    async def _place_real_market_order(self, symbol: str, side: str, amount: float) -> Optional[Dict]:
        """Place a REAL market order on Binance"""
        logger.info(f"� REAL TRADING: Colocando orden {side.upper()} para {amount} {symbol}")
        
        order = await self.exchange.create_market_order(
            symbol=symbol,
            side=side,
            amount=amount
        )
        
        logger.info(f"Orden real ejecutada: {order['id']}")
        return order
    
    async def _place_paper_market_order(self, symbol: str, side: str, amount: float) -> Optional[Dict]:
        """Place a PAPER (simulated) market order"""
        import uuid
        from datetime import datetime
        
        logger.info(f"📄 PAPER TRADING: Simulando orden {side.upper()} para {amount} {symbol}")
        
        # Get current market price
        current_price = await self.get_current_price(symbol)
        if not current_price:
            raise Exception(f"No se pudo obtener precio actual para {symbol}")
        
        # Create simulated order
        paper_order = {
            "id": f"paper_{uuid.uuid4().hex[:8]}",
            "symbol": symbol,
            "side": side.lower(),
            "amount": amount,
            "price": current_price,
            "cost": amount * current_price,
            "status": "closed",  # Paper orders are instantly "filled"
            "type": "market",
            "timestamp": int(datetime.utcnow().timestamp() * 1000),
            "datetime": datetime.utcnow().isoformat(),
            "filled": amount,
            "remaining": 0,
            "fee": {"cost": (amount * current_price) * 0.001, "currency": "USDT"},  # 0.1% fee simulation
            "paper_trade": True
        }
        
        logger.info(f"✅ PAPER TRADING: Orden simulada ejecutada - ID: {paper_order['id']}, Precio: ${current_price:.4f}")
        return paper_order
    
    async def place_limit_order(self, symbol: str, side: str, amount: float, price: float) -> Optional[Dict]:
        """Place a limit order"""
        try:
            if not self.is_connected():
                raise Exception("Not connected to Binance")
            
            logger.info(f"📝 Colocando orden límite {side.upper()} para {amount} {symbol} a ${price}")
            
            order = await self.exchange.create_limit_order(
                symbol=symbol,
                side=side,
                amount=amount,
                price=price
            )
            
            logger.info(f"Orden límite colocada: {order['id']}")
            return order
            
        except Exception as e:
            logger.error(f"Error colocando orden límite: {e}")
            return None
    
    async def get_open_orders(self, symbol: str = None) -> List[Dict]:
        """Get open orders"""
        try:
            if not self.is_connected():
                return []
            
            orders = await self.exchange.fetch_open_orders(symbol)
            return orders
            
        except Exception as e:
            logger.error(f"Error obteniendo órdenes abiertas: {e}")
            return []
    
    async def cancel_order(self, order_id: str, symbol: str) -> bool:
        """Cancel an order"""
        try:
            if not self.is_connected():
                return False
            
            await self.exchange.cancel_order(order_id, symbol)
            logger.info(f"Orden {order_id} cancelada")
            return True
            
        except Exception as e:
            logger.error(f"Error cancelando orden {order_id}: {e}")
            return False
    
    async def get_order_history(self, symbol: str, limit: int = 50) -> List[Dict]:
        """Get order history"""
        try:
            if not self.is_connected():
                return []
            
            orders = await self.exchange.fetch_my_trades(symbol, limit=limit)
            return orders
            
        except Exception as e:
            logger.error(f"Error obteniendo historial de órdenes: {e}")
            return []
    
    # ===== MÉTODOS PARA PAPER TRADING =====
    
    async def execute_paper_trade(self, symbol: str, side: str, amount: float, price: float) -> Dict:
        """Ejecutar trade en modo simulación"""
        try:
            current_price = price or await self.get_current_price(symbol)
            if not current_price:
                raise Exception("No se pudo obtener el precio actual")
            
            # Calcular costos y cantidades
            if side.lower() == 'buy':
                cost = amount * current_price
                if self.paper_balance['USDT'] < cost:
                    raise Exception(f"Saldo insuficiente. Disponible: {self.paper_balance['USDT']} USDT")
                
                # Ejecutar compra virtual
                self.paper_balance['USDT'] -= cost
                self.paper_balance['BTC'] += amount
                
            else:  # sell
                if self.paper_balance['BTC'] < amount:
                    raise Exception(f"Saldo insuficiente. Disponible: {self.paper_balance['BTC']} BTC")
                
                # Ejecutar venta virtual
                self.paper_balance['BTC'] -= amount
                self.paper_balance['USDT'] += amount * current_price
            
            trade_result = {
                'id': f"paper_{datetime.now().timestamp()}",
                'symbol': symbol,
                'side': side,
                'amount': amount,
                'price': current_price,
                'cost': amount * current_price,
                'timestamp': datetime.now().isoformat(),
                'status': 'filled',
                'mode': 'paper_trading'
            }
            
            logger.info(f"📝 Paper Trade ejecutado: {side.upper()} {amount} {symbol} @ {current_price}")
            return trade_result
            
        except Exception as e:
            logger.error(f"Error en paper trade: {e}")
            raise
    
    def toggle_trading_mode(self, enable_real_trading: bool = False) -> Dict[str, Any]:
        """Alternar entre paper trading y trading real"""
        if enable_real_trading:
            # Verificar que tenemos credenciales
            if not self.settings.BINANCE_API_KEY or not self.settings.BINANCE_SECRET_KEY:
                return {
                    'success': False,
                    'message': 'No hay credenciales de API configuradas',
                    'mode': 'paper_trading'
                }
            
            self.settings.REAL_TRADING_ENABLED = True
            self.settings.PAPER_TRADING_MODE = False
            return {
                'success': True,
                'message': 'TRADING REAL ACTIVADO - Las operaciones afectarán tu cuenta',
                'mode': 'real_trading'
            }
        else:
            self.settings.REAL_TRADING_ENABLED = False
            self.settings.PAPER_TRADING_MODE = True
            return {
                'success': True,
                'message': 'Paper Trading activado - Operaciones simuladas',
                'mode': 'paper_trading'
            }
    
    def get_trading_mode_status(self) -> Dict[str, Any]:
        """Obtener estado actual del modo de trading"""
        return {
            'paper_trading': self.settings.PAPER_TRADING_MODE,
            'real_trading': self.settings.REAL_TRADING_ENABLED,
            'has_credentials': bool(self.settings.BINANCE_API_KEY and self.settings.BINANCE_SECRET_KEY),
            'connected': self.connected,
            'paper_balance': self.paper_balance.copy()
        }
    
    async def place_order_smart(self, symbol: str, side: str, amount: float) -> Optional[Dict]:
        """Colocar orden inteligente según el modo (paper o real)"""
        try:
            if self.settings.PAPER_TRADING_MODE:
                # Ejecutar en modo simulación
                current_price = await self.get_current_price(symbol)
                return await self.execute_paper_trade(symbol, side, amount, current_price)
            
            elif self.settings.REAL_TRADING_ENABLED:
                # Ejecutar orden real
                if not self.settings.BINANCE_API_KEY or not self.settings.BINANCE_SECRET_KEY:
                    raise Exception("No hay credenciales para trading real")
                
                return await self.place_market_order(symbol, side, amount)
            
            else:
                raise Exception("Trading deshabilitado")
                
        except Exception as e:
            logger.error(f"Error en orden inteligente: {e}")
            raise
    
    async def cleanup(self):
        """Cleanup resources"""
        if self.exchange:
            await self.exchange.close()
            self.connected = False
            logger.info("Conexión con Binance cerrada")
