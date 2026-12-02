"""Modular arithmetic primitives over Z/mZ (specifically Z/26Z)."""
from typing import Tuple


def gcd(a: int, b: int) -> int:
    """Compute the greatest common divisor of two integers using Euclid's algorithm."""
    if not isinstance(a, int) or not isinstance(b, int):
        raise TypeError("Inputs must be integers.")
    a, b = abs(a), abs(b)
    while b != 0:
        a, b = b, a % b
    return a


def extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
    """Return (g, x, y) such that a*x + b*y = g = gcd(a, b)."""
    if not isinstance(a, int) or not isinstance(b, int):
        raise TypeError("Inputs must be integers.")
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r != 0:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_s, s = s, old_s - quotient * s
        old_t, t = t, old_t - quotient * t
    if old_r < 0:
        old_r, old_s, old_t = -old_r, -old_s, -old_t
    return old_r, old_s, old_t


def is_coprime(a: int, b: int) -> bool:
    """Return True if gcd(a, b) == 1."""
    return gcd(a, b) == 1


def mod_inverse(a: int, modulus: int = 26) -> int:
    """Compute the modular multiplicative inverse of a modulo modulus."""
    if modulus <= 1:
        raise ValueError("Modulus must be greater than 1.")
    g, x, _ = extended_gcd(a % modulus, modulus)
    if g != 1:
        raise ValueError(f"{a} is not invertible modulo {modulus} (gcd={g}).")
    return x % modulus
