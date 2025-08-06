"""
Script para verificar y calibrar los cálculos de EMA
Compara nuestros cálculos con los valores reales de Binance/TradingView
"""

import asyncio
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.services.binance_service import BinanceService
from app.strategies.ema_cross import EMACrossStrategy
from app.core.config import get_settings

async def test_ema_accuracy():
    """Test EMA calculation accuracy against real market data"""
    print("🔬 VERIFICACIÓN DE CÁLCULOS EMA")
    print("=" * 50)
    
    # Initialize services
    settings = get_settings()
    binance_service = BinanceService()
    strategy = EMACrossStrategy()
    
    try:
        # Initialize Binance service
        await binance_service.initialize()
        
        # Get recent klines (last 100 candles)
        print("📊 Obteniendo datos de mercado...")
        klines = await binance_service.get_klines("BNBUSDT", "1m", limit=100)
        
        if not klines:
            print("❌ Error obteniendo datos de Binance")
            return
        
        # Extract prices
        prices = [float(kline[4]) for kline in klines]  # closing prices
        
        print(f"✅ Obtenidos {len(prices)} precios")
        print(f"Precio actual: ${prices[-1]:.2f}")
        
        # Calculate our EMAs
        print("\n🧮 CALCULANDO EMAs...")
        ema_data = strategy.calculate_emas(klines)
        
        our_ema_9 = ema_data["ema_fast"][-1] if ema_data["ema_fast"] else None
        our_ema_21 = ema_data["ema_slow"][-1] if ema_data["ema_slow"] else None
        
        print(f"📈 Nuestros cálculos:")
        print(f"   EMA(9):  {our_ema_9:.6f}" if our_ema_9 else "   EMA(9):  No calculada")
        print(f"   EMA(21): {our_ema_21:.6f}" if our_ema_21 else "   EMA(21): No calculada")
        
        # Manual verification with step-by-step calculation
        print("\n🔍 VERIFICACIÓN PASO A PASO:")
        print("Últimos 5 precios:", [f"${p:.2f}" for p in prices[-5:]])
        
        # Test with a simple example
        test_prices = prices[-30:]  # Last 30 prices for testing
        ema_9_manual = strategy.calculate_ema(test_prices, 9)
        ema_21_manual = strategy.calculate_ema(test_prices, 21)
        
        print(f"\nEMA(9) últimos 5 valores:")
        for i, val in enumerate(ema_9_manual[-5:]):
            if val:
                print(f"  [{len(ema_9_manual)-5+i}]: {val:.6f}")
        
        print(f"\nEMA(21) últimos 5 valores:")
        for i, val in enumerate(ema_21_manual[-5:]):
            if val:
                print(f"  [{len(ema_21_manual)-5+i}]: {val:.6f}")
        
        # Compare with expected values (you can input manual values from TradingView)
        print("\n📊 COMPARACIÓN CON TRADINGVIEW:")
        print("Para verificar precisión, compara estos valores con TradingView:")
        print(f"Símbolo: BNBUSDT, Timeframe: 1m")
        print(f"EMA(9):  {our_ema_9:.6f}")
        print(f"EMA(21): {our_ema_21:.6f}")
        
        # Show calculation formula
        print("\n🧮 FÓRMULA UTILIZADA:")
        print("EMA = (Precio × 2/(Periodo+1)) + (EMA_Anterior × (1 - 2/(Periodo+1)))")
        print(f"Multiplier EMA(9):  {2/(9+1):.6f}")
        print(f"Multiplier EMA(21): {2/(21+1):.6f}")
        
    except Exception as e:
        print(f"❌ Error durante la verificación: {e}")
    
    finally:
        await binance_service.cleanup()

if __name__ == "__main__":
    asyncio.run(test_ema_accuracy())
