#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.config import get_settings

def main():
    print("=== DEBUG CREDENCIALES ===")
    
    settings = get_settings()
    
    print(f"BINANCE_API_KEY existe: {bool(settings.BINANCE_API_KEY)}")
    print(f"BINANCE_SECRET_KEY existe: {bool(settings.BINANCE_SECRET_KEY)}")
    
    if settings.BINANCE_API_KEY:
        print(f"BINANCE_API_KEY primeros 10 chars: {settings.BINANCE_API_KEY[:10]}...")
        print(f"BINANCE_API_KEY longitud: {len(settings.BINANCE_API_KEY)}")
    else:
        print("BINANCE_API_KEY: None o vacio")
    
    if settings.BINANCE_SECRET_KEY:
        print(f"BINANCE_SECRET_KEY primeros 10 chars: {settings.BINANCE_SECRET_KEY[:10]}...")
        print(f"BINANCE_SECRET_KEY longitud: {len(settings.BINANCE_SECRET_KEY)}")
    else:
        print("BINANCE_SECRET_KEY: None o vacio")
    
    print(f"PAPER_TRADING_MODE: {settings.PAPER_TRADING_MODE}")
    print(f"REAL_TRADING_ENABLED: {settings.REAL_TRADING_ENABLED}")

if __name__ == "__main__":
    main()
