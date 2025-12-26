# Mostly a configuration holder for now or specific fill logic
# For v1, the logic is simple enough to reside in the simulator loop or a simple helper here.

class LiquidityConfig:
    def __init__(self, liquidity_units_per_bar: int):
        self.liquidity_units_per_bar = liquidity_units_per_bar
