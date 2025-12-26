# Execution Models

## 1. Spread Model
Two spread models are implemented:
- **Fixed**: Constant spread (default 1.2 pips).
- **Dynamic**: Widens based on market volatility proxy.
  $$ Spread = Base + (Multiplier \times Volatility_{pips}) $$

## 2. Slippage Model
Slippage simulates market impact and liquidity constraints.
- **Fixed**: Constant slippage.
- **Normal**: Gaussian distribution seeded for determinism.
- **Square Root Impact**: Modeled after institutional impact functions.
  $$ Impact_{pips} = \alpha \times \sqrt{\frac{OrderSize}{Liquidity}} $$
  This ensures larger orders suffer non-linearly higher slippage.

## 3. Latency Model
Simulates the time delay between order submission and fill.
- **Constant**: Fixed millisecond delay.
- **Spikes**: Adds large delays based on a probability $p$ (e.g., 5% chance of 200ms spike).
- **Jitter**: Adds gaussian noise to the base latency.

## 4. Liquidity & Partial Fills
- **Liquidity Cap**: Defined as `liquidity_units_per_bar` (e.g., 1M units).
- **Fill Logic**: If `OrderSize > Cap`, only `Cap` is filled in the current bar.
- **Carry Over**: Remaining units are carried over to subsequent bars, creating multiple `Fill` records for a single `Order`.
- **Price Basis**: Each chunk is filled at the `Close` price of the respective bar where execution occurs.
