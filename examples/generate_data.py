import csv
import json
import random
from datetime import datetime, timedelta

def generate_data():
    # 1. Generate Bars
    print("Generating synthetic GBPUSD M1 bars...")
    start_time = datetime(2023, 1, 1, 0, 0, 0)
    price = 1.2500
    bars = []
    
    # 1000 bars
    for i in range(1000):
        ts = start_time + timedelta(minutes=i)
        
        # Simple random walk
        move = random.normalvariate(0, 0.0002)
        close = price + move
        
        # OHL construction
        _open = price
        high = max(_open, close) + abs(random.normalvariate(0, 0.0001))
        low = min(_open, close) - abs(random.normalvariate(0, 0.0001))
        
        # Volume
        volume = int(random.lognormvariate(5, 1) * 100)
        
        bars.append({
            "timestamp": ts.isoformat() + "Z",
            "open": round(_open, 5),
            "high": round(high, 5),
            "low": round(low, 5),
            "close": round(close, 5),
            "volume": volume
        })
        
        price = close

    with open("examples/gbpusd_m1_sample.csv", "w", newline='') as f:
        writer = csv.DictWriter(f, fieldnames=["timestamp", "open", "high", "low", "close", "volume"])
        writer.writeheader()
        writer.writerows(bars)
        
    # 2. Generate Orders
    print("Generating synthetic orders...")
    orders = []
    
    # Generate 50 orders
    # Sizes: Small (<5k), Med (5k-20k), Large (20k-100k), Huge (>100k)
    # Liquidity cap in CLI is 1M/min, so to test partial fills efficiently I might need bigger orders or lower cap.
    # The default config I put in CLI is 1M.
    # To demonstrate partial fills, I should inject some huge orders (e.g. 2M units).
    
    for i in range(50):
        # Random time within the bars range
        rand_min = random.randint(10, 900)
        ts = start_time + timedelta(minutes=rand_min, seconds=random.randint(0, 59))
        
        order_id = f"ORD_{i:04d}"
        side = random.choice(["BUY", "SELL"])
        
        # Size distribution
        r = random.random()
        if r < 0.4:
            units = random.randint(100, 5000) # Small
        elif r < 0.7:
            units = random.randint(5000, 20000) # Med
        elif r < 0.9:
            units = random.randint(20000, 100000) # Large
        else:
            units = random.randint(500000, 2500000) # Huge (potential partials)
            
        orders.append({
            "order_id": order_id,
            "ts": ts.isoformat() + "Z",
            "symbol": "GBPUSD",
            "side": side,
            "units": units,
            "order_type": "MARKET"
        })
        
    orders.sort(key=lambda x: x['ts'])
    
    with open("examples/orders_sample.jsonl", "w") as f:
        for o in orders:
            f.write(json.dumps(o) + "\n")

    print("Done.")

if __name__ == "__main__":
    generate_data()
