"""Run execution time benchmarks for determinant, inverse, and full KPA."""
from pathlib import Path
import _common
from hill.experiments import run_performance_experiment

if __name__ == "__main__":
    run_performance_experiment(trials=150, seed=42, out_dir=Path("results/csv"))
    print("Performance experiment completed.")
