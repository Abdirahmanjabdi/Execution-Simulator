import pytest
import os
import tempfile
import json
from execution_simulator.cli import run_simulate, run_report

class Args:
    pass

def test_simulation_determinism():
    # Setup paths
    bars_path = "examples/gbpusd_m1_sample.csv"
    orders_path = "examples/orders_sample.jsonl"
    
    if not os.path.exists(bars_path):
        pytest.skip("Data not found")
        
    with tempfile.TemporaryDirectory() as tmpdir:
        out1 = os.path.join(tmpdir, "out1")
        out2 = os.path.join(tmpdir, "out2")
        
        args1 = Args()
        args1.bars = bars_path
        args1.orders = orders_path
        args1.out = out1
        args1.seed = 999
        
        args2 = Args()
        args2.bars = bars_path
        args2.orders = orders_path
        args2.out = out2
        args2.seed = 999
        
        # Run Twice
        run_simulate(args1)
        run_simulate(args2)
        
        # Compare fills
        with open(os.path.join(out1, "fills.jsonl")) as f1, open(os.path.join(out2, "fills.jsonl")) as f2:
            assert f1.read() == f2.read()
            
        # Run report
        r_args = Args()
        r_args.fills = os.path.join(out1, "fills.jsonl")
        r_args.out = os.path.join(out1, "report.json")
        run_report(r_args)
        
        assert os.path.exists(r_args.out)
