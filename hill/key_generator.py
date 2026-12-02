"""Valid Hill cipher key generator for dimensions n in {2, 3, 4, 5, 6}."""
import random
from typing import Optional
from hill.matrix import Matrix, is_invertible_mod


def generate_valid_key(
    n: int,
    seed: Optional[int] = None,
    max_attempts: int = 10000,
    modulus: int = 26,
) -> Matrix:
    """Generate a random invertible n x n matrix over Z/modulusZ."""
    if n not in {2, 3, 4, 5, 6}:
        raise ValueError("Dimension n must be in {2, 3, 4, 5, 6}.")
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1.")
    rng = random.Random(seed)
    for _ in range(max_attempts):
        candidate = [[rng.randrange(modulus) for _ in range(n)] for _ in range(n)]
        if is_invertible_mod(candidate, modulus):
            return candidate
    raise RuntimeError(f"Failed to generate an invertible {n}x{n} key mod {modulus} within {max_attempts} attempts.")
