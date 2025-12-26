# Methodology

## Determinism
The simulator is strictly deterministic.
- Global random state is avoided.
- A single `seed` is passed to the simulator.
- Each model (Slippage, Latency) initializes its own `random.Random` instance derived from this seed.
- **Guarantee**: $f(Data, Orders, Seed) \rightarrow Fills$ is a pure function.

## Time & Fill Logic
- **Time Resolution**: M1 (1 Minute) bars.
- **Fill Price**: Defaults to Bar Close.
- **Fill Time**: $Bar_{CloseTime} + Latency$.
  - For the first chunk of a market order, if it arrives mid-bar, we still approximate fill based on Bar Close to keep the "next available price" logic consistent without tick data.
  
## Analytics
We calculate:
- **Slippage**: $Price_{Exec} - Price_{Mid}$ (Adjusted for side).
- **Fill Rate**: $\frac{FilledOrders}{TotalOrders}$.
- **Slippage Buckets**: Grouping fills by size to verify the impact model.
