import csv
import json
from datetime import datetime
from typing import Iterator, List
from ..models import Bar, Order, Side

def load_bars(filepath: str) -> Iterator[Bar]:
    with open(filepath, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Assumes ISO format timestamp in input
            yield Bar(
                ts=datetime.fromisoformat(row['timestamp'].replace('Z', '+00:00')),
                open=float(row['open']),
                high=float(row['high']),
                low=float(row['low']),
                close=float(row['close']),
                volume=float(row['volume'])
            )

def load_orders(filepath: str) -> Iterator[Order]:
    with open(filepath, 'r') as f:
        for line in f:
            if not line.strip():
                continue
            data = json.loads(line)
            yield Order(
                order_id=data['order_id'],
                ts=datetime.fromisoformat(data['ts'].replace('Z', '+00:00')),
                symbol=data['symbol'],
                side=Side(data['side']),
                units=int(data['units']),
                order_type=data.get('order_type', 'MARKET')
            )
