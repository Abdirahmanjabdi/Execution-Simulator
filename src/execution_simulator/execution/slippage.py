from abc import ABC, abstractmethod
import random
import math

class SlippageModel(ABC):
    def __init__(self, seed: int):
        self.rng = random.Random(seed)

    @abstractmethod
    def get_slippage_pips(self, units: int, liquidity_units: int) -> float:
        pass

class FixedSlippageModel(SlippageModel):
    def __init__(self, seed: int, slippage_pips: float):
        super().__init__(seed)
        self.slippage_pips = slippage_pips

    def get_slippage_pips(self, units: int, liquidity_units: int) -> float:
        return self.slippage_pips

class NormalSlippageModel(SlippageModel):
    def __init__(self, seed: int, sigma: float):
        super().__init__(seed)
        self.sigma = sigma

    def get_slippage_pips(self, units: int, liquidity_units: int) -> float:
        return self.rng.normalvariate(0, self.sigma)

class SquareRootImpactModel(SlippageModel):
    def __init__(self, seed: int, a: float):
        super().__init__(seed)
        self.a = a # Coefficient

    def get_slippage_pips(self, units: int, liquidity_units: int) -> float:
        if liquidity_units <= 0:
             # Fallback if liquidity is 0 to avoid div by zero, though simulation should prevent this
            return self.a * math.sqrt(units) 
            
        ratio = units / liquidity_units
        return self.a * math.sqrt(ratio)
