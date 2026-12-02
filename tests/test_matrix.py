import pytest
from hill.matrix import (
    adjugate_matrix,
    cofactor_matrix,
    determinant,
    is_invertible_mod,
    matrix_mod_inverse,
    matrix_multiply,
    minor_matrix,
    transpose,
)


def test_determinant_and_minors():
    M = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
    assert determinant(M) == 441
    assert minor_matrix(M, 0, 0) == [[16, 10], [17, 15]]
    assert transpose([[1, 2], [3, 4]]) == [[1, 3], [2, 4]]


def test_matrix_mod_inverse_z26():
    K = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
    assert is_invertible_mod(K, 26) is True
    K_inv = matrix_mod_inverse(K, 26)
    I = matrix_multiply(K, K_inv, 26)
    assert I == [[1, 0, 0], [0, 1, 0], [0, 0, 1]]


def test_non_invertible_matrices():
    # det = 2 != 0 over Z, but gcd(2, 26) = 2 != 1
    M_even = [[2, 0], [0, 1]]
    assert determinant(M_even) == 2
    assert is_invertible_mod(M_even, 26) is False
    with pytest.raises(ValueError):
        matrix_mod_inverse(M_even, 26)

    # det = 13 != 0 over Z, but gcd(13, 26) = 13 != 1
    M_13 = [[13, 0], [0, 1]]
    assert is_invertible_mod(M_13, 26) is False
    with pytest.raises(ValueError):
        matrix_mod_inverse(M_13, 26)
