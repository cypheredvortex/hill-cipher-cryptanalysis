"""Known-Plaintext Attack (KPA) engine for the Hill Cipher (n = 2..6)."""
from dataclasses import dataclass, field
from itertools import combinations
import random
from typing import List, Optional, Sequence, Tuple
from hill.hill_cipher import blocks_to_matrix, matrix_to_blocks, numbers_to_text
from hill.linsolve import classify_block_matrix, rank_mod_prime
from hill.matrix import Matrix, determinant, is_invertible_mod, matrix_mod_inverse, matrix_multiply
from hill.modular import gcd

BlockPair = Tuple[List[int], List[int]]


@dataclass
class AttackResult:
    """Structured outcome of a Hill Cipher known-plaintext attack."""
    status: str  # KEY_RECOVERED | INCONSISTENT_PAIRS | INSUFFICIENT_INFO | NO_INVERTIBLE_SELECTION | AMBIGUOUS_KEY
    recovered_key: Optional[Matrix] = None
    selected_indices: Optional[Tuple[int, ...]] = None
    P_matrix: Optional[Matrix] = None
    C_matrix: Optional[Matrix] = None
    det_P: Optional[int] = None
    gcd_det_26: Optional[int] = None
    combinations_tested: int = 0
    rejected_reasons: List[str] = field(default_factory=list)
    explanation: str = ""


def _deduplicate_and_check_consistency(
    pairs: Sequence[BlockPair], n: int, modulus: int = 26
) -> Tuple[bool, List[BlockPair], str]:
    """Validate dimensions, deduplicate identical plaintext blocks, and detect contradictory ciphertexts."""
    if not pairs:
        return False, [], "No plaintext-ciphertext block pairs provided."
    seen = {}
    unique_pairs: List[BlockPair] = []
    for idx, (p_blk, c_blk) in enumerate(pairs):
        if len(p_blk) != n or len(c_blk) != n:
            return False, [], f"Pair {idx} has invalid block length (expected {n})."
        p_norm = tuple(x % modulus for x in p_blk)
        c_norm = tuple(x % modulus for x in c_blk)
        if p_norm in seen:
            if seen[p_norm] != c_norm:
                return (
                    False,
                    [],
                    f"Inconsistent pairs: plaintext block {list(p_norm)} maps to both "
                    f"{list(seen[p_norm])} and {list(c_norm)}.",
                )
        else:
            seen[p_norm] = c_norm
            unique_pairs.append((list(p_norm), list(c_norm)))
    return True, unique_pairs, "OK"


def verify_key_against_pairs(key: Matrix, pairs: Sequence[BlockPair], modulus: int = 26) -> bool:
    """Verify K * p_i == c_i (mod 26) for every pair AND re-encrypt blocks independently."""
    if not is_invertible_mod(key, modulus):
        return False
    for p_blk, c_blk in pairs:
        P_col = [[v] for v in p_blk]
        C_pred = matrix_multiply(key, P_col, modulus)
        pred_blk = [row[0] for row in C_pred]
        if pred_blk != [v % modulus for v in c_blk]:
            return False
        # Independent string re-encryption check
        if numbers_to_text(pred_blk, modulus) != numbers_to_text(c_blk, modulus):
            return False
    return True


def known_plaintext_attack(
    n: int,
    pairs: Sequence[BlockPair],
    max_combinations: int = 50000,
    strategy: str = "exhaustive",
    seed: Optional[int] = 42,
    modulus: int = 26,
) -> AttackResult:
    """Execute a Known-Plaintext Attack to recover the n x n secret key K."""
    if n not in {2, 3, 4, 5, 6}:
        raise ValueError("Dimension n must be in {2, 3, 4, 5, 6}.")

    ok, unique_pairs, msg = _deduplicate_and_check_consistency(pairs, n, modulus)
    if not ok:
        status = "INCONSISTENT_PAIRS" if "Inconsistent" in msg else "INSUFFICIENT_INFO"
        return AttackResult(status=status, explanation=msg)

    m = len(unique_pairs)
    if m < n:
        return AttackResult(
            status="INSUFFICIENT_INFO",
            explanation=f"Only {m} distinct plaintext blocks available; at least {n} are required for n={n}.",
        )

    # Check overall rank modulo 2 and modulo 13 across all available blocks
    all_P = blocks_to_matrix([p for p, _ in unique_pairs])
    r2 = rank_mod_prime(all_P, 2)
    r13 = rank_mod_prime(all_P, 13)

    # Generate candidate index combinations without repetition
    all_indices = list(range(m))
    if strategy == "random" and m > n + 4:
        rng = random.Random(seed)
        seen_combos = set()
        combo_iter = []
        # Always include sequential first, then randomized unique combinations
        first = tuple(range(n))
        seen_combos.add(first)
        combo_iter.append(first)
        attempts = 0
        while len(combo_iter) < max_combinations and attempts < max_combinations * 5:
            attempts += 1
            cand = tuple(sorted(rng.sample(all_indices, n)))
            if cand not in seen_combos:
                seen_combos.add(cand)
                combo_iter.append(cand)
    else:
        combo_iter = combinations(all_indices, n)

    tested = 0
    rejected_reasons: List[str] = []

    for idxs in combo_iter:
        if tested >= max_combinations:
            break
        tested += 1
        p_sel = [unique_pairs[i][0] for i in idxs]
        c_sel = [unique_pairs[i][1] for i in idxs]
        P = blocks_to_matrix(p_sel)
        C = blocks_to_matrix(c_sel)
        det_p = determinant(P)
        g = gcd(det_p % modulus, modulus)

        if g != 1:
            if len(rejected_reasons) < 10:
                info = classify_block_matrix(P)
                rejected_reasons.append(
                    f"Selection {idxs}: det(P)={det_p}, gcd(det(P),26)={g} -> {info['classification']}"
                )
            continue

        P_inv = matrix_mod_inverse(P, modulus)
        K_cand = matrix_multiply(C, P_inv, modulus)

        if verify_key_against_pairs(K_cand, unique_pairs, modulus):
            return AttackResult(
                status="KEY_RECOVERED",
                recovered_key=K_cand,
                selected_indices=idxs,
                P_matrix=P,
                C_matrix=C,
                det_P=det_p,
                gcd_det_26=g,
                combinations_tested=tested,
                rejected_reasons=rejected_reasons,
                explanation=(
                    f"Key uniquely recovered using block indices {idxs} after {tested} combination(s). "
                    f"det(P)={det_p}, gcd(det(P),26)=1, verified on all {len(unique_pairs)} unique pairs."
                ),
            )
        else:
            return AttackResult(
                status="INCONSISTENT_PAIRS",
                combinations_tested=tested,
                rejected_reasons=rejected_reasons,
                explanation="Invertible submatrix P yielded a key K that fails on remaining pairs (inconsistent ciphertext/key).",
            )

    # No invertible n x n submatrix found among tested combinations
    if r2 < n or r13 < n:
        return AttackResult(
            status="AMBIGUOUS_KEY" if m >= n else "INSUFFICIENT_INFO",
            combinations_tested=tested,
            rejected_reasons=rejected_reasons,
            explanation=(
                f"No invertible submatrix exists: global rank mod 2 is {r2}/{n} and rank mod 13 is {r13}/{n}. "
                f"Multiple keys modulo 26 remain compatible (key space ambiguity of factor 2^{n - r2} * 13^{n - r13})."
            ),
        )

    return AttackResult(
        status="NO_INVERTIBLE_SELECTION",
        combinations_tested=tested,
        rejected_reasons=rejected_reasons,
        explanation=(
            f"Tested {tested} combinations without finding det(P) coprime to 26, although global ranks "
            f"(rank_2={r2}, rank_13={r13}) suggest full rank may be achievable with more combinations or CRT reconstruction."
        ),
    )
