"""Run dependency classification scenarios (mod 2, mod 13, mod 26, Z)."""
from pathlib import Path
import _common
from hill.experiments import run_dependency_experiment

if __name__ == "__main__":
    rows = run_dependency_experiment(seed=42, out_dir=Path("results/csv"))
    for r in rows:
        print(r)
