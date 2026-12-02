"""Run invertibility probability experiment over M_n(Z/26Z)."""
from pathlib import Path
import _common
from hill.experiments import run_probability_experiment

if __name__ == "__main__":
    rows = run_probability_experiment(trials=10000, seed=42, out_dir=Path("results/csv"))
    for r in rows:
        print(r)
