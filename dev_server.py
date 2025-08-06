"""
Servidor de desarrollo sin autenticación para probar el bot de trading
"""

import uvicorn
import asyncio
from datetime import datetime
import json
import os
from typing import Dict, Any, List
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
import pandas as pd
import numpy as np

app = FastAPI(title="Trading Bot API - Demo Mode", version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Datos simulados
fake_balance = {"USDT": 1000.0, "BTC": 0.001}
fake_signals = []
fake_trades = []
fake_prices = {"BTCUSDT": 43250.0}

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except:
                pass

manager = ConnectionManager()

@app.get("/")
async def root():
    return {"message": "Trading Bot API - Demo Mode", "status": "running"}

@app.get("/api/trading/balance")
async def get_balance():
    return {"balance": fake_balance}

@app.get("/api/trading/positions")
async def get_positions():
    return {"positions": []}

@app.get("/api/signals")
async def get_signals():
    return {"signals": fake_signals[-100:]}  # Últimas 100 señales

@app.get("/api/trading/trades")
async def get_trades():
    return {"trades": fake_trades[-50:]}  # Últimos 50 trades

@app.get("/api/market-data/{symbol}")
async def get_market_data(symbol: str = "BTCUSDT"):
    # Generar datos de precios simulados
    price = fake_prices.get(symbol, 43250.0)
    # Simular fluctuación de precio
    price_change = np.random.uniform(-0.02, 0.02)
    new_price = price * (1 + price_change)
    fake_prices[symbol] = new_price
    
    # Generar datos OHLCV simulados
    ohlcv_data = []
    base_price = new_price
    for i in range(100):
        timestamp = datetime.now().timestamp() * 1000 - (99-i) * 60000  # 1 minuto intervals
        open_price = base_price * (1 + np.random.uniform(-0.001, 0.001))
        high_price = open_price * (1 + abs(np.random.uniform(0, 0.005)))
        low_price = open_price * (1 - abs(np.random.uniform(0, 0.005)))
        close_price = open_price * (1 + np.random.uniform(-0.002, 0.002))
        volume = np.random.uniform(100, 1000)
        
        ohlcv_data.append([timestamp, open_price, high_price, low_price, close_price, volume])
        base_price = close_price
    
    # Calcular EMAs
    df = pd.DataFrame(ohlcv_data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
    df['ema_9'] = df['close'].ewm(span=9).mean()
    df['ema_21'] = df['close'].ewm(span=21).mean()
    
    return {
        "symbol": symbol,
        "price": new_price,
        "ohlcv": ohlcv_data,
        "ema_9": df['ema_9'].tolist(),
        "ema_21": df['ema_21'].tolist()
    }

@app.post("/api/trading/toggle")
async def toggle_trading():
    return {"status": "success", "message": "Demo mode - Trading simulation"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Enviar datos simulados cada 5 segundos
            await asyncio.sleep(5)
            
            # Simular nueva señal ocasionalmente
            if np.random.random() < 0.3:  # 30% probabilidad
                signal = {
                    "id": len(fake_signals) + 1,
                    "timestamp": datetime.now().isoformat(),
                    "symbol": "BTCUSDT",
                    "type": "buy" if np.random.random() > 0.5 else "sell",
                    "price": fake_prices["BTCUSDT"],
                    "ema_fast": fake_prices["BTCUSDT"] * 1.001,
                    "ema_slow": fake_prices["BTCUSDT"] * 0.999,
                    "strength": np.random.uniform(0.6, 1.0)
                }
                fake_signals.append(signal)
                
                await manager.broadcast({
                    "type": "signal",
                    "data": signal
                })
            
            # Enviar actualización de precio
            price_update = {
                "type": "price_update",
                "data": {
                    "symbol": "BTCUSDT",
                    "price": fake_prices["BTCUSDT"],
                    "timestamp": datetime.now().isoformat()
                }
            }
            await manager.broadcast(price_update)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.on_event("startup")
async def startup_event():
    print("🚀 Trading Bot Demo Server iniciado!")
    print("📊 Modo de demostración activo")
    print("🌐 Servidor disponible en: http://localhost:8001")
    print("📡 WebSocket disponible en: ws://localhost:8001/ws")

if __name__ == "__main__":
    # Crear directorios necesarios
    os.makedirs("data", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    
    uvicorn.run(
        "dev_server:app",
        host="0.0.0.0",
        port=8001,
        reload=True
    )
