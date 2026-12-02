"""Modular rank and dependency classification over Z/2Z, Z/13Z, and Z/26Z."""
from typing import Dict, List
from hill.matrix import Matrix, determinant
from hill.modular import gcd


def rank_mod_prime(matrix: Matrix, p: int) -> int:
    """Compute exact rank of a matrix over prime field GF(p) via Gaussian elimination."""
    if not matrix or not matrix[0]:
        return 0
    rows, cols = len(matrix), len(matrix[0])
    M = [[val % p for val in row] for row in matrix]
    rank = 0
    for col in range(cols):
        pivot = next((r for r in range(rank, rows) if M[r][col] != 0), None)
        if pivot is None:
            continue
        M[rank], M[pivot] = M[pivot], M[rank]
        inv = pow(M[rank][col], p - 2, p)
        for c in range(col, cols):
            M[rank][c] = (M[rank][c] * inv) % p
        for r in range(rows):
            if r != rank and M[r][col] != 0:
                factor = M[r][col]
                for c in range(col, cols):
                    M[r][c] = (M[r][c] - factor * M[rank][c]) % p
        rank += 1
        if rank == rows:
            break
    return rank


def classify_block_matrix(P: Matrix) -> Dict[str, object]:
    """Analyze a square n x n plaintext block matrix P over Z, Z/2Z, Z/13Z, and Z/26Z."""
    n = len(P)
    det_z = determinant(P)
    rank_2 = rank_mod_prime(P, 2)
    rank_13 = rank_mod_prime(P, 13)
    inv_2 = (det_z % 2) != 0
    inv_13 = (det_z % 13) != 0
    inv_26 = gcd(det_z % 26, 26) == 1

    if inv_26:
        status = "INVERTIBLE_MOD_26"
    elif det_z == 0:
        status = "DEPENDENT_OVER_Z"
    elif not inv_2 and not inv_13:
        status = "DEPENDENT_MOD_2_AND_13"
    elif not inv_2:
        status = "DEPENDENT_MOD_2_ONLY"
    else:
        status = "DEPENDENT_MOD_13_ONLY"

    return {
        "n": n,
        "det_Z": det_z,
        "gcd_det_26": gcd(det_z % 26, 26),
        "rank_mod_2": rank_2,
        "rank_mod_13": rank_13,
        "invertible_mod_2": inv_2,
        "invertible_mod_13": inv_13,
        "invertible_mod_26": inv_26,
        "classification": status,
    }
