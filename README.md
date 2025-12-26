# Execution Simulator (XES)

Deterministic execution simulator for FX/CFD market orders with spread dynamics, slippage models, latency, partial fills, and fill-quality analytics.

## Why execution simulation matters

Backtesting often breaks because it assumes:
1.  Unlimited liquidity at the top-of-book price.
2.  Zero latency.
3.  Constant spreads.

`execution-simulator` bridges the gap between signal and live performance by modeling execution friction in a controlled, reproducible way. The point isn’t to predict price — it’s to stress execution assumptions.

## Models implemented

-   **Spread**: Dynamic widening based on volatility (e.g., standard deviation of bar ranges).
-   **Slippage**: Square-root impact law (impact increases with size; **sublinear scaling**).
-   **Latency**: Seeded jitter + probabilistic spikes (e.g., transient congestion).
-   **Liquidity**: Partial fills when order size exceeds per-bar liquidity caps.

## Determinism guarantee

This simulator is **strictly deterministic**.
Same inputs + same `--seed` ⇒ identical fills, slippage, and latency outputs. This is critical for regression testing and debugging execution behavior.

## Quickstart

### Installation

Requires Python 3.11+.

```bash
pip install .
```

### Run demo

```bash
python examples/run_demo.py
```

### CLI usage

**Simulate**

```bash
python -m execution_simulator.cli simulate \
  --bars examples/gbpusd_m1_sample.csv \
  --orders examples/orders_sample.jsonl \
  --out out/ \
  --seed 123
```

**Report**

```bash
python -m execution_simulator.cli report \
  --fills out/fills.jsonl \
  --out out/execution_report.json
```

### Outputs

-   `out/fills.jsonl` — one record per fill (includes slippage/spread/latency metadata)
-   `out/rejects.jsonl` — rejects with stable reason codes (if any)
-   `out/execution_report.json` — aggregate fill-quality metrics

## Example: slippage by size bucket

The square-root impact model produces higher slippage for larger orders, visible in the report:

```json
{
  "slippage_by_size_bucket": {
    "<=5k": 0.12,
    "5k-20k": 0.25,
    "20k-100k": 0.58,
    ">100k": 1.45
  }
}
```

Larger orders experience worse execution, which naturally incentivizes order sizing and split logic upstream.

## Walkthrough (demo result)

The demo script generates synthetic GBPUSD M1 data, creates a mixed-size order stream, runs the simulator, then produces a report.

Example report:

```json
{
  "total_orders": 50,
  "fill_rate": 1.0,
  "partial_fill_rate": 0.0,
  "reject_rate": 0.0,
  "avg_slippage_pips": 0.0256,
  "p95_slippage_pips": 0.1,
  "avg_latency_ms": 55.66,
  "p95_latency_ms": 77.94,
  "slippage_by_size_bucket": {
    "<=5k": 0.0,
    "5k-20k": 0.01,
    "20k-100k": 0.02,
    ">100k": 0.09
  }
}
```

**Notes**:

-   This specific run produced no partial fills (all orders were within the per-bar liquidity cap).
-   Increase order sizes or reduce the liquidity cap to force partial fills and validate split behavior.
