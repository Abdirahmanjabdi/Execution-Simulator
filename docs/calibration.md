# Calibration Guide

## calibrating spread
To calibrate the spread model:
1. Collect historic Tick data.
2. Calculate average spread during liquid hours (London/NY overlap). Set this as `base_spread_pips`.
3. Calculate volatility ($ \sigma $) of M1 close prices.
4. Regress Spread vs. Volatility to find the `multiplier` $k$ in:
   $$ Spread = Base + k \times \sigma $$

## calibrating slippage
1. Compare your `Requested Price` (or Arrival Mid) vs. `Fill Price` in real trade logs.
2. Group by order size buckets.
3. Fit the curve $ Slippage = \alpha \sqrt{Size} $.
4. The obtained $\alpha$ is your coefficient for the `SquareRootImpactModel`.

## calibrating latency
1. Measure `OrderSendTime` vs. `ConfirmationTime` in logs.
2. Plot the histogram.
3. Use the mode as `base_latency_ms`.
4. Use the tail (p99) to define `spike_ms` and `spike_prob`.
