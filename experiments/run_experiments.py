"""Master reproducible experimental runner."""
import argparse
from pathlib import Path
import _common
from hill.experiments import (
    run_dependency_experiment,
    run_pairs_needed_experiment,
    run_performance_experiment,
    run_probability_experiment,
)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--trials", type=int, default=150)
    parser.add_argument("--out-dir", type=str, default="results/csv")
    args = parser.parse_args()

    out = Path(args.out_dir)
    run_probability_experiment(trials=args.trials * 50, seed=args.seed, out_dir=out)
    run_pairs_needed_experiment(trials=args.trials, seed=args.seed, max_pairs=20, out_dir=out)
    run_performance_experiment(trials=args.trials, seed=args.seed, out_dir=out)
    run_dependency_experiment(seed=args.seed, out_dir=out)
    print("All experimental CSVs generated successfully.")
