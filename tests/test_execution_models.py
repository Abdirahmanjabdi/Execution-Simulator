import pytest
from datetime import datetime
from execution_simulator.models import Bar, Side
from execution_simulator.execution.spread import FixedSpreadModel, DynamicSpreadModel
from execution_simulator.execution.slippage import FixedSlippageModel, SquareRootImpactModel
from execution_simulator.execution.latency import SpikeLatencyModel
from execution_simulator.execution.simulator import ExecutionSimulator
from execution_simulator.execution.liquidity import LiquidityConfig

@pytest.fixture
def sample_history():
    return [
        Bar(datetime.now(), 1.0, 1.001, 0.999, 1.0005, 100),
        Bar(datetime.now(), 1.0, 1.002, 0.998, 1.0010, 200), # Volatile
    ]

def test_fixed_spread():
    model = FixedSpreadModel(spread_pips=2.0)
    assert model.get_spread_pips(None, []) == 2.0

def test_dynamic_spread(sample_history):
    # Base 1.0. 
    # History has volatility. 
    model = DynamicSpreadModel(base_spread_pips=1.0, multiplier=10.0)
    spread = model.get_spread_pips(None, sample_history)
    assert spread > 1.0

def test_slippage_sqrt_impact():
    seed = 42
    model = SquareRootImpactModel(seed, a=0.5)
    
    # 100 units / 10000 liq = 0.01 ratio. sqrt(0.01) = 0.1. Impact = 0.5 * 0.1 = 0.05 pips
    s1 = model.get_slippage_pips(100, 10000)
    
    # 400 units / 10000 liq = 0.04 ratio. sqrt(0.04) = 0.2. Impact = 0.5 * 0.2 = 0.10 pips
    s2 = model.get_slippage_pips(400, 10000)
    
    # Impact should increase with size
    assert s2 > s1
    assert abs(s2 - (s1 * 2)) < 0.0001 # Correct scaling

def test_latency_spike():
    seed = 42 # Deterministic
    model = SpikeLatencyModel(seed, base_latency_ms=10, spike_prob=0.5, spike_ms=100)
    # Check multiple samples to ensure we get spikes roughly 50% of time (statistically)
    # Or just check simple determinism
    lat = model.get_latency_ms()
    assert lat >= 10

