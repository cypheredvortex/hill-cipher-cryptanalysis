import pytest
from hill.hill_cipher import generate_known_pairs
from hill.key_generator import generate_valid_key
from hill.known_plaintext import known_plaintext_attack


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6])
def test_attack_all_dimensions(n):
    K = generate_valid_key(n, seed=2026 + n)
    pt = "THEQUICKBROWNFOXJUMPSOVERTHELAZYDOGCRYPTOGRAPHYISGREAT"
    pairs = generate_known_pairs(pt, K)
    res = known_plaintext_attack(n, pairs)
    assert res.status == "KEY_RECOVERED"
    assert res.recovered_key == K


def test_attack_skips_non_invertible_initial_blocks():
    K = [[5, 8], [17, 3]]
    # First two blocks [0,0] and [2,0] give det=0; 3rd block [0,1] makes [2,0],[0,1] invertible (det=2? No, use [1,0] and [0,1])
    bad1 = [0, 0]
    bad2 = [2, 0]
    good1 = [1, 0]
    good2 = [0, 1]
    from hill.hill_cipher import blocks_to_matrix, matrix_multiply, matrix_to_blocks
    p_blocks = [bad1, bad2, good1, good2]
    c_blocks = matrix_to_blocks(matrix_multiply(K, blocks_to_matrix(p_blocks), 26))
    pairs = list(zip(p_blocks, c_blocks))
    res = known_plaintext_attack(2, pairs)
    assert res.status == "KEY_RECOVERED"
    assert res.recovered_key == K
    assert res.combinations_tested > 1


def test_attack_error_states():
    # Inconsistent pairs
    res_inc = known_plaintext_attack(2, [([1, 0], [2, 3]), ([1, 0], [4, 5])])
    assert res_inc.status == "INCONSISTENT_PAIRS"

    # Insufficient info
    res_ins = known_plaintext_attack(3, [([1, 2, 3], [4, 5, 6])])
    assert res_ins.status == "INSUFFICIENT_INFO"

    # Ambiguous / dependent blocks
    res_amb = known_plaintext_attack(2, [([2, 0], [6, 8]), ([4, 0], [12, 16])])
    assert res_amb.status == "AMBIGUOUS_KEY"
