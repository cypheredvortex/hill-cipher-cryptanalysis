from pathlib import Path
from hill.experiments import run_dependency_experiment, run_probability_experiment


def test_experiments_smoke(tmp_path: Path):
    rows = run_probability_experiment(dimensions=[2, 3], trials=50, seed=1, out_dir=tmp_path)
    assert len(rows) == 2
    assert (tmp_path / "probability.csv").exists()
    assert (tmp_path / "probability.csv.meta.json").exists()

    dep = run_dependency_experiment(seed=1, out_dir=tmp_path)
    assert len(dep) == 6
