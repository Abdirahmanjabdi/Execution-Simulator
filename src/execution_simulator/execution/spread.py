from abc import ABC, abstractmethod
from typing import List
from ..models import Bar

class SpreadModel(ABC):
    @abstractmethod
    def get_spread_pips(self, bar: Bar, history: List[Bar]) -> float:
        pass

class FixedSpreadModel(SpreadModel):
    def __init__(self, spread_pips: float):
        self.spread_pips = spread_pips

    def get_spread_pips(self, bar: Bar, history: List[Bar]) -> float:
        return self.spread_pips

class DynamicSpreadModel(SpreadModel):
    def __init__(self, base_spread_pips: float, multiplier: float = 1.0, window: int = 20):
        self.base_spread_pips = base_spread_pips
        self.multiplier = multiplier
        self.window = window

    def get_spread_pips(self, bar: Bar, history: List[Bar]) -> float:
        if len(history) < self.window:
            return self.base_spread_pips
        
        # Calculate volatility proxy (ATR-like or simply range std dev)
        # Using simplified high-low range average for this MVP
        recent_ranges = [(b.high - b.low) for b in history[-self.window:]]
        avg_range = sum(recent_ranges) / len(recent_ranges)
        
        # This is a very simplified dynamic model: spread widens if recent volatility is high
        # In a real model we'd normalize this against a long-term average
        # Here we just use the multiplier to scale it up slightly based on local activity
        # Ideally: spread = base + (k * z_score_of_vol)
        # For MVP: spread = base * (1 + (avg_range / close * 1000)) # naive scaling
        
        # Let's stick to the user's prompt suggestion: spread_pips = base + k * rolling_vol_z
        # but Z-score needs more history/stats. 
        # Let's simply implementations: base + (multiplier * std_dev(close))
        
        closes = [b.close for b in history[-self.window:]]
        mean_close = sum(closes) / len(closes)
        variance = sum((x - mean_close) ** 2 for x in closes) / len(closes)
        std_dev = variance ** 0.5
        
        # Scale std_dev to pips approximately (assuming GBPUSD ~1.2)
        # If std_dev is 0.0010 (10 pips), and multiplier is 0.5
        # spread = base + 0.5 * 10 = base + 5 pips.
        
        # Let's assume multiplier acts on the pip value of volatility
        pip_size = 0.0001
        vol_pips = std_dev / pip_size
        
        return self.base_spread_pips + (self.multiplier * vol_pips * 0.1) # Scaling factor to keep it meaningful
