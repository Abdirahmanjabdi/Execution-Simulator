import os
import sys
import subprocess

def run_demo():
    print("Running Execution Simulator Demo...")
    
    # Paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    src_dir = os.path.join(base_dir, 'src')
    
    # Ensure data exists(logic unchanged usually, but for cleanliness let's keep the import trick or just run it)
    data_path = os.path.join(base_dir, "examples", "gbpusd_m1_sample.csv")
    if not os.path.exists(data_path):
        print("Data not found, generating...")
        # Use subprocess to run generate to avoid import issues if not needed
        subprocess.check_call([sys.executable, os.path.join(base_dir, "examples", "generate_data.py")], cwd=base_dir)

    # Prepare Environment with PYTHONPATH
    env = os.environ.copy()
    env["PYTHONPATH"] = src_dir + os.pathsep + env.get("PYTHONPATH", "")
    
    # Run Simulation
    print("\n[Simulator] Running simulation...")
    sim_cmd = [
        sys.executable, "-m", "execution_simulator.cli", "simulate",
        "--bars", os.path.join("examples", "gbpusd_m1_sample.csv"),
        "--orders", os.path.join("examples", "orders_sample.jsonl"),
        "--out", "out",
        "--seed", "123"
    ]
    subprocess.check_call(sim_cmd, cwd=base_dir, env=env)
    
    # Run Report
    print("\n[Report] Generating report...")
    rep_cmd = [
        sys.executable, "-m", "execution_simulator.cli", "report",
        "--fills", os.path.join("out", "fills.jsonl"),
        "--out", os.path.join("out", "execution_report.json")
    ]
    subprocess.check_call(rep_cmd, cwd=base_dir, env=env)
    
    print("\nCheck 'out/' directory for results.")
    
    # Print head of report
    report_path = os.path.join(base_dir, "out", "execution_report.json")
    if os.path.exists(report_path):
        with open(report_path, 'r') as f:
            print("\nExecution Report Snippet:")
            print(f.read())

if __name__ == "__main__":
    run_demo()
