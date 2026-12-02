"""Hill Cipher encryption and decryption using column-vector convention over A=0..Z=25."""
import re
from typing import List, Tuple
from hill.matrix import Matrix, matrix_mod_inverse, matrix_multiply, validate_square_matrix

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def normalize_text(text: str) -> str:
    """Strip non-alphabetic characters and convert to uppercase A-Z."""
    return re.sub(r"[^A-Za-z]", "", text).upper()


def text_to_numbers(text: str) -> List[int]:
    """Convert normalized A-Z string to integers 0..25."""
    clean = normalize_text(text)
    return [ord(ch) - ord("A") for ch in clean]


def numbers_to_text(nums: List[int], modulus: int = 26) -> str:
    """Convert integers 0..25 to uppercase A-Z string."""
    return "".join(chr((val % modulus) + ord("A")) for val in nums)


def split_into_blocks(text: str, n: int, pad_char: str = "X") -> List[List[int]]:
    """Split normalized text into column vectors of length n, padding with pad_char if needed."""
    if len(pad_char) != 1 or not pad_char.isalpha():
        raise ValueError("pad_char must be a single alphabetic character.")
    clean = normalize_text(text)
    pad_val = ord(pad_char.upper()) - ord("A")
    nums = [ord(ch) - ord("A") for ch in clean]
    rem = len(nums) % n
    if rem != 0:
        nums.extend([pad_val] * (n - rem))
    return [nums[i : i + n] for i in range(0, len(nums), n)]


def blocks_to_matrix(blocks: List[List[int]]) -> Matrix:
    """Arrange k column vectors of dimension n into an n x k matrix."""
    if not blocks:
        raise ValueError("Block list cannot be empty.")
    n = len(blocks[0])
    if any(len(b) != n for b in blocks):
        raise ValueError("All blocks must have the same dimension n.")
    return [[blocks[col][row] for col in range(len(blocks))] for row in range(n)]


def matrix_to_blocks(M: Matrix) -> List[List[int]]:
    """Extract k column vectors of dimension n from an n x k matrix."""
    if not M or not M[0]:
        raise ValueError("Matrix cannot be empty.")
    n, k = len(M), len(M[0])
    return [[M[row][col] for row in range(n)] for col in range(k)]


def encrypt(plaintext: str, key: Matrix, pad_char: str = "X", modulus: int = 26) -> str:
    """Encrypt plaintext using C = K * P (mod 26) with column blocks."""
    n = validate_square_matrix(key)
    blocks = split_into_blocks(plaintext, n, pad_char=pad_char)
    if not blocks:
        return ""
    P = blocks_to_matrix(blocks)
    C = matrix_multiply(key, P, modulus)
    c_blocks = matrix_to_blocks(C)
    flat = [val for block in c_blocks for val in block]
    return numbers_to_text(flat, modulus)


def decrypt(ciphertext: str, key: Matrix, modulus: int = 26) -> str:
    """Decrypt ciphertext using P = K^-1 * C (mod 26) with column blocks."""
    n = validate_square_matrix(key)
    clean = normalize_text(ciphertext)
    if len(clean) % n != 0:
        raise ValueError(f"Ciphertext length ({len(clean)}) must be a multiple of block dimension {n}.")
    k_inv = matrix_mod_inverse(key, modulus)
    blocks = split_into_blocks(clean, n)
    C = blocks_to_matrix(blocks)
    P = matrix_multiply(k_inv, C, modulus)
    p_blocks = matrix_to_blocks(P)
    flat = [val for block in p_blocks for val in block]
    return numbers_to_text(flat, modulus)


def generate_known_pairs(
    plaintext: str, key: Matrix, pad_char: str = "X", modulus: int = 26
) -> List[Tuple[List[int], List[int]]]:
    """Generate aligned (plaintext_block, ciphertext_block) pairs."""
    n = validate_square_matrix(key)
    p_blocks = split_into_blocks(plaintext, n, pad_char=pad_char)
    P = blocks_to_matrix(p_blocks)
    C = matrix_multiply(key, P, modulus)
    c_blocks = matrix_to_blocks(C)
    return list(zip(p_blocks, c_blocks))
