"""
Advanced Trading Bot Backend
FastAPI application for trading bot with EMA Cross strategy
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import asyncio
import json
from datetime import datetime
from typing import List

from app.api import trading, signals, market_data
from routers import configuration
from app.core.config import get_settings
from app.services.binance_service import BinanceService
from app.services.trading_service import TradingService
from app.strategies.ema_cross import EMACrossStrategy
from app.utils.logger import get_logger

# Initialize settings and logger
settings = get_settings()
logger = get_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Advanced Trading Bot API",
    description="Backend API for EMA Cross Trading Bot",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (for serving React build)
# app.mount("/static", StaticFiles(directory="frontend/build/static"), name="static")

# Include API routers
app.include_router(trading.router, prefix="/api/v1/trading", tags=["trading"])
app.include_router(signals.router, prefix="/api/v1/signals", tags=["signals"])
app.include_router(market_data.router, prefix="/api/v1/market", tags=["market"])
app.include_router(configuration.router, prefix="/api/v1/config", tags=["configuration"])

# Global services
binance_service = None
trading_service = None
ema_strategy = None

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Nueva conexión WebSocket establecida. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"Conexión WebSocket cerrada. Total: {len(self.active_connections)}")

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        await websocket.send_text(json.dumps(message))

    async def broadcast(self, message: dict):
        if self.active_connections:
            disconnected = []
            for connection in self.active_connections:
                try:
                    await connection.send_text(json.dumps(message))
                except:
                    disconnected.append(connection)
            
            # Remove disconnected connections
            for connection in disconnected:
                self.disconnect(connection)

manager = ConnectionManager()

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    global binance_service, trading_service, ema_strategy
    
    logger.info("Iniciando Trading Bot Backend...")
    
    try:
        # Initialize Binance service
        binance_service = BinanceService()
        await binance_service.initialize()
        
        # Initialize EMA Cross strategy with configuration
        # Get current configuration
        from routers.configuration import current_config
        ema_strategy = EMACrossStrategy(
            fast_period=current_config.ema_short,
            slow_period=current_config.ema_long,
            symbol=current_config.symbol,
            timeframe=current_config.timeframe
        )
        
        # Initialize trading service
        trading_service = TradingService(
            exchange_service=binance_service,
            strategy=ema_strategy
        )
        
        # Set global references for API endpoints
        from app.api import trading, signals, market_data
        trading.trading_service = trading_service
        trading.binance_service = binance_service
        signals.ema_strategy = ema_strategy
        signals.binance_service = binance_service
        market_data.binance_service = binance_service
        market_data.ema_strategy = ema_strategy
        
        # Start background tasks
        asyncio.create_task(market_data_stream())
        asyncio.create_task(signal_monitoring())
        
        logger.info("Backend inicializado correctamente")
        
    except Exception as e:
        logger.error(f"Error durante la inicialización: {e}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Cerrando Trading Bot Backend...")
    
    if binance_service:
        await binance_service.cleanup()

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced Trading Bot API",
        "version": "1.0.0",
        "status": "running",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.post("/api/v1/config/reload-strategy")
async def reload_strategy():
    """Reload strategy with current configuration"""
    global ema_strategy, trading_service
    
    try:
        # Get current configuration
        from routers.configuration import current_config
        
        if binance_service is None:
            raise HTTPException(status_code=503, detail="Binance service not available")
        
        # Create new strategy instance
        new_strategy = EMACrossStrategy(
            fast_period=current_config.ema_short,
            slow_period=current_config.ema_long,
            symbol=current_config.symbol,
            timeframe=current_config.timeframe
        )
        
        # Update global strategy
        ema_strategy = new_strategy
        
        # Update references in API modules
        from app.api import trading, signals, market_data
        signals.ema_strategy = new_strategy
        market_data.ema_strategy = new_strategy
        
        # Update trading service
        if trading_service is not None:
            trading_service.strategy = new_strategy
        
        logger.info(f"🔄 Estrategia recargada: EMA {current_config.ema_short}/{current_config.ema_long}")
        
        return {
            "message": "Strategy reloaded successfully",
            "config": {
                "ema_short": current_config.ema_short,
                "ema_long": current_config.ema_long,
                "symbol": current_config.symbol,
                "timeframe": current_config.timeframe
            }
        }
        
    except Exception as e:
        logger.error(f"Error reloading strategy: {e}")
        raise HTTPException(status_code=500, detail=f"Error reloading strategy: {str(e)}")

def get_current_strategy():
    """Get current strategy instance"""
    return ema_strategy

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "services": {
            "binance": binance_service.is_connected() if binance_service else False,
            "trading": trading_service.is_active() if trading_service else False
        },
        "timestamp": datetime.utcnow().isoformat()
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time data"""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and handle ping messages
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                if message.get("type") == "ping":
                    await websocket.send_text(json.dumps({"type": "pong"}))
            except:
                pass  # Ignore invalid messages
    except WebSocketDisconnect:
        manager.disconnect(websocket)

async def market_data_stream():
    """Background task for streaming market data"""
    logger.info("Iniciando stream de datos de mercado...")
    analysis_counter = 0
    
    while True:
        try:
            if binance_service and binance_service.is_connected():
                # Get latest market data with more recent data
                klines = await binance_service.get_klines("BTCUSDT", "1m", limit=100)
                
                if klines:
                    # Calculate EMAs
                    ema_data = ema_strategy.calculate_emas(klines)
                    
                    # Broadcast market data to WebSocket clients
                    await manager.broadcast({
                        "type": "market_data",
                        "symbol": "BTCUSDT",
                        "timestamp": datetime.utcnow().isoformat(),
                        "data": {
                            "price": float(klines[-1][4]),  # Close price
                            "ema_fast": ema_data["ema_fast"][-1] if len(ema_data["ema_fast"]) > 0 else None,
                            "ema_slow": ema_data["ema_slow"][-1] if len(ema_data["ema_slow"]) > 0 else None,
                            "volume": float(klines[-1][5])
                        }
                    })
                    
                    # Send market analysis every 3 seconds for faster updates
                    analysis_counter += 1
                    if analysis_counter >= 3:
                        market_analysis = ema_strategy.analyze_market_condition(ema_data)
                        
                        # Add timestamp and force update
                        market_analysis["last_update"] = datetime.utcnow().isoformat()
                        market_analysis["candle_time"] = datetime.fromtimestamp(int(klines[-1][0]) / 1000).isoformat()
                        
                        logger.info(f"Enviando analisis actualizado: {market_analysis['trend']} - Precio: {market_analysis['price']}")
                        
                        await manager.broadcast({
                            "type": "market_analysis",
                            "symbol": "BTCUSDT",
                            "timestamp": datetime.utcnow().isoformat(),
                            "analysis": market_analysis
                        })
                        analysis_counter = 0
            
            await asyncio.sleep(1)  # Update every second
            
        except Exception as e:
            logger.error(f"Error en market_data_stream: {e}")
            await asyncio.sleep(5)

async def signal_monitoring():
    """Background task for monitoring trading signals"""
    logger.info("Iniciando monitoreo de senales...")
    
    while True:
        try:
            if trading_service and trading_service.is_active():
                # Monitor existing positions for SL/TP
                if settings.PAPER_TRADING_MODE and settings.AUTO_TRADING_ENABLED:
                    closed_positions = await trading_service.monitor_positions("BTCUSDT")
                    
                    # Broadcast closed positions
                    for pos in closed_positions:
                        await manager.broadcast({
                            "type": "position_closed",
                            "timestamp": datetime.utcnow().isoformat(),
                            "position": pos
                        })
                
                # Check for new signals
                signal = await trading_service.check_signals()
                
                if signal:
                    logger.info(f"Nueva señal detectada: {signal}")
                    
                    # Broadcast signal to WebSocket clients
                    await manager.broadcast({
                        "type": "trading_signal",
                        "timestamp": datetime.utcnow().isoformat(),
                        "signal": signal
                    })
                    
                    # Execute trade if auto-trading is enabled
                    if settings.AUTO_TRADING_ENABLED:
                        # Add risk assessment to signal
                        risk_assessment = await trading_service.evaluate_risk_for_trade(signal)
                        signal["risk_assessment"] = risk_assessment
                        
                        trade_result = await trading_service.execute_trade(signal)
                        
                        if trade_result:
                            await manager.broadcast({
                                "type": "trade_executed",
                                "timestamp": datetime.utcnow().isoformat(),
                                "trade": trade_result
                            })
            
            await asyncio.sleep(5)  # Check every 5 seconds
            
        except Exception as e:
            logger.error(f"Error en signal_monitoring: {e}")
            await asyncio.sleep(10)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=["app"]
    )
