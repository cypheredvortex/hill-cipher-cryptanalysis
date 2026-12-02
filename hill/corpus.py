"""Natural-language English/French sample corpus for realistic plaintext block experiments."""
import random
from typing import List
from hill.hill_cipher import split_into_blocks

SAMPLE_CORPUS = (
    "CRYPTOGRAPHY IN AN ALGEBRAIC ALPHABET WAS INTRODUCED BY LESTER S HILL IN NINETEEN TWENTY NINE "
    "LINEAR TRANSFORMATIONS MODULO TWENTY SIX PROVIDE POLYGRAPHIC DIFFUSION ACROSS BLOCKS OF LETTERS "
    "HOWEVER PURE LINEARITY RENDERS THE SYSTEM VULNERABLE TO KNOWN PLAINTEXT CRYPTANALYSIS WHENEVER "
    "N LINEARLY INDEPENDENT BLOCKS OVER THE RING OF INTEGERS MODULO TWENTY SIX ARE INTERCEPTED BY AN ADVERSARY "
    "BY THE CHINESE REMAINDER THEOREM INVERTIBILITY MODULO TWENTY SIX REQUIRES SIMULTANEOUS INVERTIBILITY "
    "MODULO TWO AND MODULO THIRTEEN WHICH OCCURS WITH HIGH PROBABILITY FOR UNIFORMLY DISTRIBUTED VECTORS"
)


def sample_natural_blocks(n: int, num_blocks: int, seed: int = 42) -> List[List[int]]:
    """Extract num_blocks blocks of length n from natural text starting at a seeded offset."""
    all_blocks = split_into_blocks(SAMPLE_CORPUS * 10, n)
    rng = random.Random(seed)
    start = rng.randint(0, max(0, len(all_blocks) - num_blocks - 1))
    return all_blocks[start : start + num_blocks]
