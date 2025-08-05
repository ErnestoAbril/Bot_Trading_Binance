"""
Configu    # Binance Configuration
    BINANCE_API_KEY: Optional[str] = None
    BINANCE_SECRET_KEY: Optional[str] = None
    BINANCE_TESTNET: bool = False  # Cambiado a False para usar mainnet
    BINANCE_TESTNET_API_KEY: Optional[str] = None
    BINANCE_TESTNET_SECRET_KEY: Optional[str] = None management for the trading bot
"""

from pydantic_settings import BaseSettings
from functools import lru_cache
import os
from typing import Optional

class Settings(BaseSettings):
    """Application settings"""
    
    # API Configuration
    BINANCE_API_KEY: Optional[str] = None
    BINANCE_SECRET_KEY: Optional[str] = None
    BINANCE_TESTNET: bool = False  # Por defecto usar mainnet
    BINANCE_TESTNET_API_KEY: Optional[str] = None
    BINANCE_TESTNET_SECRET_KEY: Optional[str] = None
    
    # Trading Configuration
    AUTO_TRADING_ENABLED: bool = False
    PAPER_TRADING_MODE: bool = True  # Por defecto en modo simulación
    REAL_TRADING_ENABLED: bool = False  # Requiere confirmación del usuario
    DEFAULT_SYMBOL: str = "BTCUSDT"
    DEFAULT_TIMEFRAME: str = "1m"
    TRADE_AMOUNT: float = 10.0  # USDT
    MAX_OPEN_POSITIONS: int = 3
    
    # Paper Trading Configuration (cuenta virtual)
    PAPER_INITIAL_BALANCE: float = 10000.0  # USDT inicial para simulación
    PAPER_BALANCE_USDT: float = 10000.0
    PAPER_BALANCE_BTC: float = 0.0
    
    # EMA Strategy Configuration
    EMA_FAST_PERIOD: int = 9
    EMA_SLOW_PERIOD: int = 21
    
    # Database Configuration
    DATABASE_URL: str = "sqlite:///./trading_bot.db"
    
    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/trading_bot.log"
    
    # WebSocket Configuration
    WS_HOST: str = "0.0.0.0"
    WS_PORT: int = 8000
    
    # File paths for data storage
    SIGNALS_FILE: str = "data/signals.json"
    TRADES_FILE: str = "data/trades.json"
    
    # Security
    SECRET_KEY: str = "your-secret-key-here"
    
    # Additional fields for notifications (optional)
    EMAIL_HOST: Optional[str] = None
    EMAIL_PORT: Optional[int] = None
    DEBUG: Optional[bool] = None
    DEFAULT_LANGUAGE: Optional[str] = None
    THEME: Optional[str] = None

    model_config = {
        "env_file": ".env",
        "case_sensitive": True,
        "extra": "allow"  # Allow extra fields
    }

@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
