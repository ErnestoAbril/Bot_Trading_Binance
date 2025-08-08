from dataclasses import dataclass
from typing import Optional

@dataclass
class PaperPosition:
    id: str
    symbol: str
    side: str
    entry_price: float
    quantity: float
    entry_time: str
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    stop_loss_percentage: float = 0.0
    take_profit_percentage: float = 0.0
    status: str = "open"
    exit_price: Optional[float] = None
    exit_time: Optional[str] = None
    pnl_usdt: float = 0.0
    pnl_percentage: float = 0.0
    fees_paid: float = 0.0
