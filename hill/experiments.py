"""Reproducible experimental campaigns for Hill Cipher Cryptanalysis."""
import csv
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import random
import statistics
import time
from typing import Dict, List
from hill.corpus import sample_natural_blocks
from hill.hill_cipher import blocks_to_matrix, matrix_multiply, matrix_to_blocks
from hill.key_generator import generate_valid_key
from hill.known_plaintext import known_plaintext_attack
from hill.linsolve import classify_block_matrix
from hill.matrix import determinant, is_invertible_mod, matrix_mod_inverse


def write_csv_with_meta(filepath: Path, rows: List[Dict], meta: Dict) -> None:
    filepath.parent.mkdir(parents=True, exist_ok=True)
    if rows:
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
    meta_full = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "program_version": "1.0.0",
        **meta,
    }
    with open(str(filepath) + ".meta.json", "w", encoding="utf-8") as mf:
        json.dump(meta_full, mf, indent=2)


def theoretical_invertibility_prob(n: int) -> float:
    """Exact theoretical probability P(gcd(det(M), 26) = 1) for uniform M in M_n(Z/26Z)."""
    prob = 1.0
    for i in range(1, n + 1):
        prob *= (1.0 - 1.0 / (2 ** i)) * (1.0 - 1.0 / (13 ** i))
    return prob


def run_probability_experiment(
    dimensions: List[int] = [2, 3, 4, 5, 6], trials: int = 5000, seed: int = 42, out_dir: Path = Path("results/csv")
) -> List[Dict]:
    rng = random.Random(seed)
    rows = []
    for n in dimensions:
        inv_count = 0
        for _ in range(trials):
            M = [[rng.randrange(26) for _ in range(n)] for _ in range(n)]
            if is_invertible_mod(M, 26):
                inv_count += 1
        emp = inv_count / trials
        theo = theoretical_invertibility_prob(n)
        rows.append({
            "n": n,
            "trials": trials,
            "theoretical_prob": round(theo, 6),
            "empirical_prob": round(emp, 6),
            "abs_error": round(abs(theo - emp), 6),
        })
    write_csv_with_meta(
        out_dir / "probability.csv",
        rows,
        {"experiment": "invertibility_probability", "seed": seed, "trials": trials, "dimensions": dimensions},
    )
    return rows


def run_pairs_needed_experiment(
    dimensions: List[int] = [2, 3, 4, 5, 6],
    trials: int = 100,
    max_pairs: int = 20,
    seed: int = 42,
    out_dir: Path = Path("results/csv"),
) -> None:
    rng = random.Random(seed)
    for source_type in ("uniform", "text"):
        rows = []
        for n in dimensions:
            for t in range(trials):
                trial_seed = rng.randint(0, 10**9)
                key = generate_valid_key(n, seed=trial_seed)
                if source_type == "uniform":
                    t_rng = random.Random(trial_seed + 1)
                    p_blocks = [[t_rng.randrange(26) for _ in range(n)] for _ in range(max_pairs)]
                else:
                    p_blocks = sample_natural_blocks(n, max_pairs, seed=trial_seed + 1)
                P_all = blocks_to_matrix(p_blocks)
                C_all = matrix_multiply(key, P_all, 26)
                c_blocks = matrix_to_blocks(C_all)
                all_pairs = list(zip(p_blocks, c_blocks))

                pairs_available_needed = None
                combos_tested = None
                for k in range(n, max_pairs + 1):
                    res = known_plaintext_attack(n, all_pairs[:k], max_combinations=5000)
                    if res.status == "KEY_RECOVERED":
                        pairs_available_needed = k
                        combos_tested = res.combinations_tested
                        break
                rows.append({
                    "n": n,
                    "trial": t,
                    "source": source_type,
                    "pairs_used_in_P": n,
                    "pairs_available_needed": pairs_available_needed if pairs_available_needed is not None else -1,
                    "success": 1 if pairs_available_needed is not None else 0,
                    "combinations_tested": combos_tested if combos_tested is not None else -1,
                })
        write_csv_with_meta(
            out_dir / f"pairs_needed_{source_type}.csv",
            rows,
            {"experiment": f"pairs_needed_{source_type}", "seed": seed, "trials": trials, "max_pairs": max_pairs},
        )


def run_performance_experiment(
    dimensions: List[int] = [2, 3, 4, 5, 6], trials: int = 100, seed: int = 42, out_dir: Path = Path("results/csv")
) -> List[Dict]:
    rng = random.Random(seed)
    rows = []
    for n in dimensions:
        for t in range(trials):
            key = generate_valid_key(n, seed=rng.randint(0, 10**9))
            # Ensure an invertible P matrix for timing det and inv
            P = generate_valid_key(n, seed=rng.randint(0, 10**9))
            t0 = time.perf_counter()
            _ = determinant(P)
            t_det = (time.perf_counter() - t0) * 1000.0

            t0 = time.perf_counter()
            _ = matrix_mod_inverse(P, 26)
            t_inv = (time.perf_counter() - t0) * 1000.0

            # Full attack timing with n+3 random pairs
            p_blocks = [[rng.randrange(26) for _ in range(n)] for _ in range(n + 3)]
            C_mat = matrix_multiply(key, blocks_to_matrix(p_blocks), 26)
            pairs = list(zip(p_blocks, matrix_to_blocks(C_mat)))
            t0 = time.perf_counter()
            res = known_plaintext_attack(n, pairs)
            t_att = (time.perf_counter() - t0) * 1000.0

            rows.append({
                "n": n,
                "trial": t,
                "det_ms": round(t_det, 6),
                "inv_ms": round(t_inv, 6),
                "attack_ms": round(t_att, 6),
                "combinations_tested": res.combinations_tested,
            })
    write_csv_with_meta(
        out_dir / "performance.csv",
        rows,
        {"experiment": "performance_benchmarks", "seed": seed, "trials": trials, "dimensions": dimensions},
    )
    return rows


def run_dependency_experiment(seed: int = 42, out_dir: Path = Path("results/csv")) -> List[Dict]:
    """Construct and classify the 6 required algebraic dependency scenarios."""
    key = [[3, 5], [2, 7]]  # det = 21 - 10 = 11, gcd(11, 26) = 1
    scenarios = [
        ("1_invertible_mod_26", [[1, 0], [0, 1]]),
        ("2_indep_Z_not_mod_26", [[2, 0], [0, 1]]),       # det = 2 (fails mod 2)
        ("3_dependent_mod_2", [[1, 3], [1, 5]]),          # col2 == col1 mod 2, det = 2
        ("4_dependent_mod_13", [[1, 14], [2, 28]]),       # col2 == col1 mod 13, det = 0
        ("5_dependent_mod_26", [[3, 6], [4, 8]]),         # col2 = 2*col1
        ("6_insufficient_single_block", [[5], [9]]),      # 2x1 matrix
    ]
    rows = []
    for name, P in scenarios:
        if len(P[0]) == 2:
            info = classify_block_matrix(P)
            C = matrix_multiply(key, P, 26)
            pairs = list(zip(matrix_to_blocks(P), matrix_to_blocks(C)))
            res = known_plaintext_attack(2, pairs)
            rows.append({
                "scenario": name,
                "det_Z": info["det_Z"],
                "gcd_det_26": info["gcd_det_26"],
                "rank_mod_2": info["rank_mod_2"],
                "rank_mod_13": info["rank_mod_13"],
                "classification": info["classification"],
                "attack_status": res.status,
            })
        else:
            C = matrix_multiply(key, P, 26)
            pairs = list(zip(matrix_to_blocks(P), matrix_to_blocks(C)))
            res = known_plaintext_attack(2, pairs)
            rows.append({
                "scenario": name,
                "det_Z": "N/A",
                "gcd_det_26": "N/A",
                "rank_mod_2": 1,
                "rank_mod_13": 1,
                "classification": "UNDERDETERMINED_SYSTEM",
                "attack_status": res.status,
            })
    write_csv_with_meta(
        out_dir / "dependency_scenarios.csv",
        rows,
        {"experiment": "dependency_scenarios", "seed": seed},
    )
    return rows
