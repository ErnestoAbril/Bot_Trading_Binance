import sys
import asyncio
from app.strategies.ema_cross import EMACrossStrategy
from app.services.binance_service import BinanceService

async def test_emas():
    print('Iniciando prueba de EMAs...')
    
    binance = BinanceService()
    await binance.initialize()
    
    strategy = EMACrossStrategy(9, 21, 'BTCUSDT', '1m')
    
    # Get latest klines
    klines = await binance.get_klines('BTCUSDT', '1m', 50)
    print(f'Obtenidas {len(klines)} velas')
    
    ema_data = strategy.calculate_emas(klines)
    
    print('\nUltimos precios de cierre:')
    for i, price in enumerate(ema_data['prices'][-5:]):
        idx = len(ema_data['prices']) - 5 + i
        print(f'  {idx}: ${price:.4f}')
    
    print('\nUltimas EMAs calculadas:')
    print('EMA 9 (rapida):')
    for i, ema in enumerate(ema_data['ema_fast'][-5:]):
        idx = len(ema_data['ema_fast']) - 5 + i
        print(f'  {idx}: ${ema:.4f}')
    
    print('EMA 21 (lenta):')  
    for i, ema in enumerate(ema_data['ema_slow'][-5:]):
        idx = len(ema_data['ema_slow']) - 5 + i
        print(f'  {idx}: ${ema:.4f}')
    
    print(f'\nEMA 9 actual: ${ema_data["ema_fast"][-1]:.4f}')
    print(f'EMA 21 actual: ${ema_data["ema_slow"][-1]:.4f}')
    
    await binance.cleanup()

if __name__ == "__main__":
    asyncio.run(test_emas())
