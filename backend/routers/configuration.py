from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import json
import os

router = APIRouter()

# Configuration data model
class TradingConfiguration(BaseModel):
    # Trading Settings
    symbol: str = "BTCUSDT"
    timeframe: str = "5m"  # Timeframe for analysis
    quantity_type: str = "percentage"  # percentage or fixed
    quantity_value: float = 10.0  # 10% or fixed amount
    max_positions: int = 3
    
    # Risk Management
    take_profit_enabled: bool = True
    take_profit_percentage: float = 2.0
    stop_loss_enabled: bool = True
    stop_loss_percentage: float = 1.0
    
    # Strategy Parameters
    strategy: str = "ema_cross"
    ema_short: int = 9
    ema_long: int = 21
    confidence_threshold: int = 75  # Confidence threshold for trade execution (30-95%)
    rsi_period: int = 14
    rsi_overbought: int = 70
    rsi_oversold: int = 30
    
    # Exchange Settings
    exchange: str = "binance"
    
    # Advanced Settings
    manual_mode: bool = False
    notifications_enabled: bool = True
    max_daily_trades: int = 10
    cooldown_period: int = 300  # 5 minutes in seconds

# Global configuration storage
config_file_path = os.path.join(os.path.dirname(__file__), "../config/bot_configuration.json")
default_config = TradingConfiguration()

def load_configuration() -> TradingConfiguration:
    """Load configuration from file or return default"""
    try:
        if os.path.exists(config_file_path):
            with open(config_file_path, 'r') as f:
                config_data = json.load(f)
                print(f"Configuration loaded from: {config_file_path}")
                
                # Ensure all required fields exist with defaults
                default_values = TradingConfiguration().model_dump()
                for key, default_value in default_values.items():
                    if key not in config_data:
                        config_data[key] = default_value
                        print(f"Added missing field '{key}' with default value: {default_value}")
                
                # Create configuration object
                config = TradingConfiguration(**config_data)
                
                # Save back to file to ensure all fields are present
                save_configuration(config)
                
                return config
        else:
            print(f"Configuration file not found, creating default at: {config_file_path}")
            # Create default configuration file
            default_config_instance = TradingConfiguration()
            save_configuration(default_config_instance)
            return default_config_instance
    except Exception as e:
        print(f"Error loading configuration: {e}")
        return default_config

def save_configuration(config: TradingConfiguration) -> bool:
    """Save configuration to file"""
    try:
        # Ensure config directory exists
        os.makedirs(os.path.dirname(config_file_path), exist_ok=True)
        
        with open(config_file_path, 'w') as f:
            json.dump(config.model_dump(), f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving configuration: {e}")
        return False

# Global configuration instance
current_config = load_configuration()

@router.get("/configuration", response_model=TradingConfiguration)
async def get_configuration():
    """Get current bot configuration"""
    global current_config
    return current_config

@router.put("/configuration")
async def update_configuration(config: TradingConfiguration):
    """Update bot configuration"""
    global current_config
    
    try:
        # Validate configuration
        if config.quantity_value <= 0:
            raise HTTPException(status_code=400, detail="Quantity value must be positive")
        
        if config.take_profit_percentage <= 0 or config.stop_loss_percentage <= 0:
            raise HTTPException(status_code=400, detail="TP/SL percentages must be positive")
        
        if config.ema_short >= config.ema_long:
            raise HTTPException(status_code=400, detail="Short EMA period must be less than long EMA period")
        
        # Update configuration
        current_config = config
        
        # Save to file
        if not save_configuration(config):
            raise HTTPException(status_code=500, detail="Failed to save configuration")
        
        # Notify strategy update (if available)
        await update_strategy_configuration(config)
        
        # Notify trading service about configuration change
        await update_trading_service_configuration(config)
        
        return {"message": "Configuration updated successfully", "config": config}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating configuration: {str(e)}")

async def update_strategy_configuration(config: TradingConfiguration):
    """Update strategy configuration in main module"""
    try:
        # Import here to avoid circular imports
        import main
        
        # Check if services are initialized
        if main.ema_strategy is not None and main.binance_service is not None:
            # Create new strategy instance with updated configuration
            from app.strategies.ema_cross import EMACrossStrategy
            
            new_strategy = EMACrossStrategy(
                fast_period=config.ema_short,
                slow_period=config.ema_long,
                symbol=config.symbol,
                timeframe=config.timeframe
            )
            
            # Replace global strategy instance
            main.ema_strategy = new_strategy
            
            # Update references in API modules
            from app.api import trading, signals, market_data
            signals.ema_strategy = new_strategy
            market_data.ema_strategy = new_strategy
            
            # Update trading service if needed
            if main.trading_service is not None:
                main.trading_service.strategy = new_strategy
            
            print(f"🔄 Estrategia actualizada: EMA {config.ema_short}/{config.ema_long}, Symbol: {config.symbol}")
            
    except Exception as e:
        print(f"Warning: No se pudo actualizar la estrategia en runtime: {e}")
        # This is not a critical error, strategy will be updated on next restart

async def update_trading_service_configuration(config: TradingConfiguration):
    """Update trading service configuration"""
    try:
        # Import here to avoid circular imports
        import main
        
        # Check if trading service is initialized
        if main.trading_service is not None:
            # Update trading service configuration
            main.trading_service.update_configuration({
                'max_positions': config.max_positions,
                'trade_amount': config.quantity_value
            })
            
            # Update paper trading manager configuration
            if hasattr(main.trading_service, 'paper_manager') and main.trading_service.paper_manager is not None:
                main.trading_service.paper_manager.update_configuration({
                    'stop_loss_percentage': config.stop_loss_percentage,
                    'take_profit_percentage': config.take_profit_percentage
                })
            
            print(f"🔄 Trading service actualizado: max_positions={config.max_positions}")
            print(f"🔄 Paper Trading actualizado: SL={config.stop_loss_percentage}% | TP={config.take_profit_percentage}%")
            
    except Exception as e:
        print(f"Warning: No se pudo actualizar trading service en runtime: {e}")
        # This is not a critical error, configuration will be updated on next restart

@router.post("/configuration/reset")
async def reset_configuration():
    """Reset configuration to defaults"""
    global current_config
    
    try:
        current_config = TradingConfiguration()
        
        if not save_configuration(current_config):
            raise HTTPException(status_code=500, detail="Failed to save default configuration")
        
        return {"message": "Configuration reset to defaults", "config": current_config}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error resetting configuration: {str(e)}")

@router.get("/configuration/strategies")
async def get_available_strategies():
    """Get list of available trading strategies"""
    strategies = [
        {
            "id": "ema_cross",
            "name": "EMA Cross",
            "description": "Buy when short EMA crosses above long EMA, sell when crosses below",
            "parameters": ["ema_short", "ema_long"]
        },
        {
            "id": "rsi_oversold",
            "name": "RSI Mean Reversion",
            "description": "Buy when RSI is oversold, sell when overbought",
            "parameters": ["rsi_period", "rsi_overbought", "rsi_oversold"]
        },
        {
            "id": "combined",
            "name": "Combined Strategy",
            "description": "Combines EMA Cross and RSI signals",
            "parameters": ["ema_short", "ema_long", "rsi_period", "rsi_overbought", "rsi_oversold"]
        }
    ]
    
    return {"strategies": strategies}

@router.get("/configuration/symbols")
async def get_available_symbols():
    """Get list of available trading symbols"""
    symbols = [
        {"symbol": "BTCUSDT", "name": "Bitcoin/USDT"},
        {"symbol": "ETHUSDT", "name": "Ethereum/USDT"},
        {"symbol": "BNBUSDT", "name": "BNB/USDT"},
        {"symbol": "ADAUSDT", "name": "Cardano/USDT"},
        {"symbol": "SOLUSDT", "name": "Solana/USDT"},
        {"symbol": "DOTUSDT", "name": "Polkadot/USDT"},
        {"symbol": "LINKUSDT", "name": "Chainlink/USDT"},
        {"symbol": "MATICUSDT", "name": "Polygon/USDT"},
        {"symbol": "AVAXUSDT", "name": "Avalanche/USDT"},
        {"symbol": "UNIUSDT", "name": "Uniswap/USDT"}
    ]
    
    return {"symbols": symbols}

@router.get("/configuration/exchanges")
async def get_available_exchanges():
    """Get list of available exchanges"""
    exchanges = [
        {
            "id": "binance",
            "name": "Binance",
            "status": "active",
            "features": ["spot", "margin", "futures"]
        }
        # Future exchanges can be added here
    ]
    
    return {"exchanges": exchanges}

@router.post("/configuration/validate")
async def validate_configuration(config: TradingConfiguration):
    """Validate configuration without saving"""
    try:
        # Perform validation
        errors = []
        warnings = []
        
        if config.quantity_value <= 0:
            errors.append("Quantity value must be positive")
        
        if config.take_profit_percentage <= 0:
            errors.append("Take profit percentage must be positive")
        
        if config.stop_loss_percentage <= 0:
            errors.append("Stop loss percentage must be positive")
        
        if config.ema_short >= config.ema_long:
            errors.append("Short EMA period must be less than long EMA period")
        
        if config.stop_loss_percentage >= config.take_profit_percentage:
            warnings.append("Stop loss percentage is higher than or equal to take profit percentage")
        
        if config.max_daily_trades > 50:
            warnings.append("High number of daily trades may result in excessive fees")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }
    
    except Exception as e:
        return {
            "valid": False,
            "errors": [f"Validation error: {str(e)}"],
            "warnings": []
        }

@router.post("/configuration/export")
async def export_configuration():
    """Export current configuration as JSON"""
    global current_config
    
    try:
        from datetime import datetime
        export_data = {
            "timestamp": datetime.now().isoformat(),
            "version": "1.0",
            "configuration": current_config.model_dump()
        }
        
        return {
            "message": "Configuration exported successfully",
            "data": export_data
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error exporting configuration: {str(e)}")

@router.post("/configuration/import")
async def import_configuration(import_data: dict):
    """Import configuration from JSON"""
    global current_config
    
    try:
        # Validate import data structure
        if "configuration" not in import_data:
            raise HTTPException(status_code=400, detail="Invalid import data: missing 'configuration' field")
        
        # Create configuration from imported data
        new_config = TradingConfiguration(**import_data["configuration"])
        
        # Update configuration
        current_config = new_config
        
        # Save to file
        if not save_configuration(current_config):
            raise HTTPException(status_code=500, detail="Failed to save imported configuration")
        
        return {
            "message": "Configuration imported successfully",
            "config": current_config
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error importing configuration: {str(e)}")
