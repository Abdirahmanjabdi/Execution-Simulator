import heapq
from typing import List, Iterator, Deque
from collections import deque
from datetime import timedelta
import logging

from ..models import Bar, Order, Fill, Side, Reject
from .spread import SpreadModel
from .slippage import SlippageModel
from .latency import LatencyModel
from .liquidity import LiquidityConfig

# Constants
PIP_SIZE = 0.0001
ONE_MINUTE = timedelta(minutes=1)

class ExecutionSimulator:
    def __init__(
        self,
        spread_model: SpreadModel,
        slippage_model: SlippageModel,
        latency_model: LatencyModel,
        liquidity_config: LiquidityConfig,
        seed: int
    ):
        self.spread_model = spread_model
        self.slippage_model = slippage_model
        self.latency_model = latency_model
        self.liquidity_config = liquidity_config
        self.logger = logging.getLogger(__name__)

    def simulate(self, bars: Iterator[Bar], orders: Iterator[Order]) -> Iterator[Fill | Reject]:
        # We need to process bars and orders in time order.
        # Since orders and bars might not be perfectly aligned or interleave,
        # we'll assume both iterators are sorted by time (standard assumption).
        
        # We'll peek at the next order.
        
        # Internal state for partial fills: mapping order_id -> remaining_units
        # Actually, we can just push "Active Orders" into a deque that we process for each bar.
        # If an order is partially filled, we update its units and keep it in the deque (or push to a 'next_bar_queue').
        
        pending_orders: Deque[Order] = deque()
        active_splits = {} # order_id -> remaining_units
        
        # Make orders peekable or load all (if memory allows). 
        # For a simulator, loading orders into memory is usually fine (JSONL is usually not TBs for this scope).
        # Bars can be streamed.
        
        all_orders = sorted(list(orders), key=lambda x: x.ts)
        order_idx = 0
        n_orders = len(all_orders)
        
        fill_counter = 0

        # We need to maintain a history buffer for the Spread Model if it's dynamic
        # Assuming minimal history needed per the dynamic model spec
        history_buffer: List[Bar] = []
        MAX_HISTORY = 50 

        for bar in bars:
            history_buffer.append(bar)
            if len(history_buffer) > MAX_HISTORY:
                history_buffer.pop(0)

            # Move orders that happened ON or BEFORE this bar's close time into pending
            # Convention: Bar TS is Open Time. Bar covers [TS, TS + 1min).
            # Order is valid for this bar if Bar.TS <= Order.TS < Bar.TS + 1min
            # OR if it's a carry-over.
            
            bar_end_time = bar.ts + ONE_MINUTE
            
            while order_idx < n_orders and all_orders[order_idx].ts < bar_end_time:
                # If order is extremely old (behind current bar), we might reject or fill immediately 
                # (assuming gap in bars).
                # For simplicity, just add to pending.
                pending_orders.append(all_orders[order_idx])
                order_idx += 1
            
            # Process pending orders
            # We must use a new list for next loop to strictly separate "current bar processing"
            # from "next bar processing" for partials.
            
            next_bar_orders: Deque[Order] = deque()
            
            while pending_orders:
                order = pending_orders.popleft()
                
                # Check Liquidity
                remaining = active_splits.get(order.order_id, order.units)
                
                fill_amt = min(remaining, self.liquidity_config.liquidity_units_per_bar)
                
                # Models
                spread = self.spread_model.get_spread_pips(bar, history_buffer)
                
                # Using fill_amt for slippage calculation? 
                # "slip_pips = a * sqrt(units / liquidity_units)"
                # Should `units` be the parent order size or the chunk size? 
                # Usually parent size drives impact, but execution of *this chunk* causes specific slippage.
                # Let's use the chunk size `fill_amt` for impact of THIS trade.
                # Actually, strictly speaking, market impact is often a function of total meta-order size.
                # But for a "fill-based" simulator, per-fill impact is easier to reason about.
                slippage = self.slippage_model.get_slippage_pips(fill_amt, self.liquidity_config.liquidity_units_per_bar)
                
                latency = self.latency_model.get_latency_ms()
                
                # Price Basis: Close of the bar
                # Price = Close +/- (Spread/2) +/- Slippage
                # Buy: Ask = Mid + Spread/2. Slippage adds cost (higher price).
                # Sell: Bid = Mid - Spread/2. Slippage adds cost (lower price).
                # Wait, "Close" is usually Bid or Mid? In FX, Standard is Bid? Or Mid?
                # "OHLCV bars" usually Mid or Bid.
                # Let's assume Close is MID price for simplicity unless specified. 
                # "price basis uses bar close +/- half_spread +/- slippage"
                
                mid_price = bar.close
                half_spread = (spread * PIP_SIZE) / 2
                slip_price = slippage * PIP_SIZE
                
                if order.side == Side.BUY:
                    # Buy at Ask + Slippage
                    # Ask = Mid + HalfSpread
                    # Fill = Ask + Slip (adds to price)
                    exec_price = mid_price + half_spread + slip_price
                else:
                    # Sell at Bid - Slippage
                    # Bid = Mid - HalfSpread
                    # Fill = Bid - Slip (subtracts from price)
                    exec_price = mid_price - half_spread - slip_price
                
                # Latency adds to Order TS?
                # "The simulator outputs... latency_ms".
                # If it's a partial fill carried over, the "base time" is the Bar Close time?
                # "remaining goes to next bar(s) with updated price basis (close of each bar)"
                # This implies the fill effectively happens at the Bar Close.
                # So Fill TS = Bar.ts + 1min (approx) + Latency? Or Order.TS + Latency?
                # If it's the first chunk, maybe Order.TS + Latency.
                # If it's a carry over, it's definitely constrained by the bar time.
                # Let's use:
                # First chunk: max(Order.ts, Bar.close_time?) -> No, usually just Order.ts + Latency (simulated immediate fill attempt)
                # Subsequent chunks: Bar.close_time + Latency.
                
                if order.order_id not in active_splits:
                    # First fill attempt
                    base_ts = order.ts
                else:
                    base_ts = bar.ts + ONE_MINUTE # Close time
                
                fill_ts = base_ts + timedelta(milliseconds=latency)
                fill_id = f"{order.order_id}_{fill_counter}"
                fill_counter += 1
                
                yield Fill(
                    fill_id=fill_id,
                    order_id=order.order_id,
                    ts=fill_ts,
                    symbol=order.symbol,
                    side=order.side,
                    requested_units=order.units,
                    filled_units=fill_amt,
                    price=round(exec_price, 5),
                    spread_pips=round(spread, 2),
                    slippage_pips=round(slippage, 2),
                    latency_ms=round(latency, 2)
                )
                
                remaining -= fill_amt
                
                if remaining > 0:
                    active_splits[order.order_id] = remaining
                    next_bar_orders.append(order)
                else:
                    if order.order_id in active_splits:
                        del active_splits[order.order_id]
            
            pending_orders = next_bar_orders
            
        # End of bars. 
        # If pending orders remain, they are REJECTED (Out of Session / No Data)
        while pending_orders:
            o = pending_orders.popleft()
            yield Reject(
                order_id=o.order_id,
                ts=o.ts, # Or max time
                reason="REJECT_NO_MARKET_DATA"
            )

