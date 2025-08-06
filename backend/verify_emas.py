#!/usr/bin/env python
"""
Script de verificación de EMAs con Binance
"""
import pandas as pd
import numpy as np

def calculate_ema(prices, period):
    """Calcular EMA usando pandas"""
    df = pd.DataFrame({'close': prices})
    ema = df['close'].ewm(span=period, adjust=False).mean()
    return ema.tolist()

def main():
    print("🧪 Verificación de EMAs - Bot vs Binance")
    print("=" * 50)
    
    # Simular algunos precios de prueba
    test_prices = [
        92000.00, 92100.50, 91950.25, 92200.75, 92050.30,
        92300.80, 92150.45, 92400.90, 92250.60, 92500.15,
        92350.70, 92600.20, 92450.85, 92700.40, 92550.95,
        92800.50, 92650.05, 92900.60, 92750.15, 93000.70
    ]
    
    print(f"📊 Precios de prueba (últimos 5):")
    for i, price in enumerate(test_prices[-5:], len(test_prices)-4):
        print(f"  {i}: ${price:.2f}")
    
    # Calcular EMAs 9 y 21
    ema9 = calculate_ema(test_prices, 9)
    ema21 = calculate_ema(test_prices, 21)
    
    print(f"\n📈 EMA 9 (últimos 5):")
    for i, ema in enumerate(ema9[-5:], len(ema9)-4):
        print(f"  {i}: ${ema:.4f}")
    
    print(f"\n📈 EMA 21 (últimos 5):")
    for i, ema in enumerate(ema21[-5:], len(ema21)-4):
        print(f"  {i}: ${ema:.4f}")
    
    print(f"\n✅ Valores actuales:")
    print(f"   Precio actual: ${test_prices[-1]:.2f}")
    print(f"   EMA 9 actual: ${ema9[-1]:.4f}")
    print(f"   EMA 21 actual: ${ema21[-1]:.4f}")
    
    # Verificar tendencia
    if ema9[-1] > ema21[-1]:
        print(f"   Tendencia: ALCISTA (EMA 9 > EMA 21)")
    else:
        print(f"   Tendencia: BAJISTA (EMA 9 < EMA 21)")
    
    print(f"\n💡 Notas:")
    print(f"   - EMAs usando pandas.ewm(span=period, adjust=False)")
    print(f"   - Timeframe configurado: 1m")
    print(f"   - Periods: EMA 9 / EMA 21")
    print(f"   - Estos valores deberían coincidir con Binance")

if __name__ == "__main__":
    main()
