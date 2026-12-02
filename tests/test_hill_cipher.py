import pytest
from hill.hill_cipher import decrypt, encrypt, generate_known_pairs
from hill.key_generator import generate_valid_key


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6])
def test_encrypt_decrypt_roundtrip(n):
    K = generate_valid_key(n, seed=99 + n)
    pt = "ATTACKATDAWNWITHFULLMATHEMATICALRIGOR"
    ct = encrypt(pt, K)
    rec = decrypt(ct, K)
    assert rec.startswith(pt)
    assert len(rec) % n == 0


def test_known_pairs_alignment():
    K = [[3, 3], [2, 5]]
    pairs = generate_known_pairs("HELP", K)
    assert len(pairs) == 2
    assert pairs[0][0] == [7, 4]  # H, E
    assert pairs[0][1] == [7, 8]  # (3*7+3*4)%26=7, (2*7+5*4)%26=8
