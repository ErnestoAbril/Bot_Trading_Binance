"""
EMA Cross Strategy - Detección de cruces de medias móviles
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import json
from pathlib import Path

from app.core.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

class EMACrossStrategy:
    """
    Estrategia de cruces de EMAs (Exponential Moving Averages)
    - EMA rápida (9 períodos) vs EMA lenta (21 períodos)
    - Señal de compra: EMA rápida cruza por encima de EMA lenta
    - Señal de venta: EMA rápida cruza por debajo de EMA lenta
    """
    
    def __init__(self, fast_period: int = 9, slow_period: int = 21, symbol: str = "BTCUSDT", timeframe: str = "1m"):
        self.fast_period = fast_period
        self.slow_period = slow_period
        self.symbol = symbol
        self.timeframe = timeframe
        self.settings = get_settings()
        
        # Estado interno
        self.last_signal = None
        self.last_cross_time = None
        self.signals_history = []
        self.last_ema_data = None  # Para debug y monitoreo
        
        # Ensure data directory exists
        Path("data").mkdir(exist_ok=True)
        
        logger.info(f"EMA Cross Strategy inicializada - Fast: {fast_period}, Slow: {slow_period}, Symbol: {symbol}")
    
    def calculate_ema(self, prices: List[float], period: int) -> List[float]:
        """
        Calculate Exponential Moving Average usando la fórmula exacta de TradingView/Binance
        EMA = (Price * 2/(period+1)) + (Previous_EMA * (1 - 2/(period+1)))
        """
        if len(prices) < 1:
            return []
        
        ema_values = []
        multiplier = 2.0 / (period + 1)
        
        # First EMA value is the first price (or SMA of first 'period' values)
        if len(prices) >= period:
            # Use SMA for the first EMA value (more accurate)
            first_ema = sum(prices[:period]) / period
            ema_values = [None] * (period - 1) + [first_ema]
            
            # Calculate subsequent EMA values
            for i in range(period, len(prices)):
                ema = (prices[i] * multiplier) + (ema_values[-1] * (1 - multiplier))
                ema_values.append(ema)
        else:
            # Not enough data - return None values
            ema_values = [None] * len(prices)
        
        return ema_values
    
    def verify_ema_calculation(self, prices: List[float], period: int, expected_ema: float = None) -> Dict:
        """
        Verificar cálculo de EMA contra valores esperados
        Útil para debugging y calibración
        """
        ema_values = self.calculate_ema(prices, period)
        
        result = {
            "period": period,
            "data_points": len(prices),
            "last_price": prices[-1] if prices else None,
            "calculated_ema": ema_values[-1] if ema_values and ema_values[-1] is not None else None,
            "expected_ema": expected_ema,
            "difference": None,
            "accuracy_percentage": None
        }
        
        if expected_ema and result["calculated_ema"]:
            result["difference"] = abs(result["calculated_ema"] - expected_ema)
            result["accuracy_percentage"] = (1 - result["difference"] / expected_ema) * 100
        
        return result
    
    def calculate_emas(self, klines: List[List]) -> Dict[str, List[float]]:
        """Calculate both EMAs from klines data"""
        # Necesitamos más datos para EMAs precisas
        min_required = max(self.slow_period * 2, 50)  # Al menos 50 datos o 2x el período lento
        
        if len(klines) < min_required:
            return {"ema_fast": [], "ema_slow": [], "prices": []}
        
        # Extract closing prices
        closes = [float(kline[4]) for kline in klines]
        
        # Calculate EMAs
        ema_fast = self.calculate_ema(closes, self.fast_period)
        ema_slow = self.calculate_ema(closes, self.slow_period)
        
        return {
            "ema_fast": ema_fast,
            "ema_slow": ema_slow,
            "prices": closes,
            "timestamps": [kline[0] for kline in klines]
        }
    
    def detect_cross(self, ema_data: Dict[str, List[float]]) -> Optional[Dict]:
        """
        Detect EMA cross signals
        Returns: Dict with signal info or None
        """
        ema_fast = ema_data["ema_fast"]
        ema_slow = ema_data["ema_slow"]
        prices = ema_data["prices"]
        timestamps = ema_data["timestamps"]
        
        if len(ema_fast) < 2 or len(ema_slow) < 2:
            return None
        
        # Get last two values (current and previous)
        fast_current = ema_fast[-1]
        fast_previous = ema_fast[-2]
        slow_current = ema_slow[-1]
        slow_previous = ema_slow[-2]
        
        # Skip if any value is None
        if None in [fast_current, fast_previous, slow_current, slow_previous]:
            return None
        
        signal = None
        signal_type = None
        
        # Detect bullish cross (fast EMA crosses above slow EMA)
        if fast_previous <= slow_previous and fast_current > slow_current:
            signal_type = "BUY"
            signal = {
                "type": signal_type,
                "timestamp": datetime.utcnow().isoformat(),
                "kline_timestamp": timestamps[-1],
                "symbol": self.symbol,
                "price": prices[-1],
                "ema_fast": fast_current,
                "ema_slow": slow_current,
                "cross_type": "bullish",
                "confidence": self.calculate_confidence(ema_data),
                "timeframe": self.timeframe
            }
            logger.info(f"🟢 SEÑAL DE COMPRA detectada en {self.symbol} - Precio: ${prices[-1]:.4f}")
        
        # Detect bearish cross (fast EMA crosses below slow EMA)
        elif fast_previous >= slow_previous and fast_current < slow_current:
            signal_type = "SELL"
            signal = {
                "type": signal_type,
                "timestamp": datetime.utcnow().isoformat(),
                "kline_timestamp": timestamps[-1],
                "symbol": self.symbol,
                "price": prices[-1],
                "ema_fast": fast_current,
                "ema_slow": slow_current,
                "cross_type": "bearish",
                "confidence": self.calculate_confidence(ema_data),
                "timeframe": self.timeframe
            }
            logger.info(f"🔴 SEÑAL DE VENTA detectada en {self.symbol} - Precio: ${prices[-1]:.4f}")
        
        # Save signal if detected
        if signal:
            self.last_signal = signal
            self.last_cross_time = datetime.utcnow()
            self.signals_history.append(signal)
            self.save_signal_to_file(signal)
        
        return signal
    
    def calculate_confidence(self, ema_data: Dict[str, List[float]]) -> float:
        """
        Calculate signal confidence based on:
        - EMA separation (wider gap = higher confidence)
        - Price momentum
        - Volume (if available)
        """
        ema_fast = ema_data["ema_fast"]
        ema_slow = ema_data["ema_slow"]
        prices = ema_data["prices"]
        
        if len(ema_fast) < 5 or len(ema_slow) < 5:
            return 0.5  # Default confidence
        
        # Calculate EMA separation percentage
        current_separation = abs(ema_fast[-1] - ema_slow[-1]) / ema_slow[-1] * 100
        
        # Calculate price momentum (rate of change)
        price_momentum = (prices[-1] - prices[-5]) / prices[-5] * 100
        
        # Base confidence on separation (0.3 to 0.9)
        confidence = min(0.9, max(0.3, current_separation * 10))
        
        # Adjust based on momentum alignment
        if (ema_fast[-1] > ema_slow[-1] and price_momentum > 0) or \
           (ema_fast[-1] < ema_slow[-1] and price_momentum < 0):
            confidence += 0.1
        
        return min(1.0, confidence)
    
    def analyze_market_condition(self, ema_data: Dict[str, List[float]]) -> Dict:
        """Analyze current market condition"""
        ema_fast = ema_data["ema_fast"]
        ema_slow = ema_data["ema_slow"]
        prices = ema_data["prices"]
        
        if len(ema_fast) < 10:
            return {"condition": "insufficient_data"}
        
        current_price = prices[-1]
        fast_current = ema_fast[-1]
        slow_current = ema_slow[-1]
        
        # Determine trend
        if fast_current > slow_current:
            trend = "bullish"
        elif fast_current < slow_current:
            trend = "bearish"
        else:
            trend = "neutral"
        
        # Calculate EMA slope (trend strength)
        fast_slope = (ema_fast[-1] - ema_fast[-5]) / 5
        slow_slope = (ema_slow[-1] - ema_slow[-5]) / 5
        
        # Price position relative to EMAs
        price_above_fast = current_price > fast_current
        price_above_slow = current_price > slow_current
        
        return {
            "condition": "analyzed",
            "trend": trend,
            "price": current_price,
            "ema_fast": fast_current,
            "ema_slow": slow_current,
            "fast_slope": fast_slope,
            "slow_slope": slow_slope,
            "price_above_fast": price_above_fast,
            "price_above_slow": price_above_slow,
            "separation_pct": abs(fast_current - slow_current) / slow_current * 100
        }
    
    def save_signal_to_file(self, signal: Dict):
        """Save signal to JSON file for auditing"""
        try:
            signals_file = Path(self.settings.SIGNALS_FILE)
            
            # Load existing signals
            signals = []
            if signals_file.exists():
                with open(signals_file, 'r') as f:
                    signals = json.load(f)
            
            # Add new signal
            signals.append(signal)
            
            # Keep only last 1000 signals
            if len(signals) > 1000:
                signals = signals[-1000:]
            
            # Save back to file
            with open(signals_file, 'w') as f:
                json.dump(signals, f, indent=2)
            
            logger.info(f"💾 Señal guardada en {signals_file}")
            
        except Exception as e:
            logger.error(f"Error guardando señal: {e}")
    
    def get_recent_signals(self, limit: int = 10) -> List[Dict]:
        """Get recent signals from history"""
        return self.signals_history[-limit:] if self.signals_history else []
    
    def get_strategy_stats(self) -> Dict:
        """Get strategy performance statistics"""
        if not self.signals_history:
            return {"total_signals": 0}
        
        buy_signals = [s for s in self.signals_history if s["type"] == "BUY"]
        sell_signals = [s for s in self.signals_history if s["type"] == "SELL"]
        
        return {
            "total_signals": len(self.signals_history),
            "buy_signals": len(buy_signals),
            "sell_signals": len(sell_signals),
            "last_signal": self.last_signal,
            "last_cross_time": self.last_cross_time.isoformat() if self.last_cross_time else None,
            "avg_confidence": sum(s["confidence"] for s in self.signals_history) / len(self.signals_history)
        }
