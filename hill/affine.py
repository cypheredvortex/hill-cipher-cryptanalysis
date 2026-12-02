"""Affine cipher E(x) = (a*x + b) mod 26 for structural comparison with Hill Cipher."""
from hill.hill_cipher import normalize_text, numbers_to_text, text_to_numbers
from hill.modular import gcd, mod_inverse


def affine_encrypt(plaintext: str, a: int, b: int, modulus: int = 26) -> str:
    if gcd(a, modulus) != 1:
        raise ValueError(f"Multiplier a={a} is not coprime to {modulus}.")
    nums = text_to_numbers(plaintext)
    enc = [(a * x + b) % modulus for x in nums]
    return numbers_to_text(enc, modulus)


def affine_decrypt(ciphertext: str, a: int, b: int, modulus: int = 26) -> str:
    a_inv = mod_inverse(a, modulus)
    nums = text_to_numbers(ciphertext)
    dec = [(a_inv * (y - b)) % modulus for y in nums]
    return numbers_to_text(dec, modulus)
