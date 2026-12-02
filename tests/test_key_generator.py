import pytest
from hill.key_generator import generate_valid_key
from hill.matrix import is_invertible_mod


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6])
def test_generate_valid_key_dimensions(n):
    k1 = generate_valid_key(n, seed=123)
    k2 = generate_valid_key(n, seed=123)
    assert k1 == k2
    assert len(k1) == n and all(len(r) == n for r in k1)
    assert is_invertible_mod(k1, 26) is True


def test_invalid_dimension_raises():
    with pytest.raises(ValueError):
        generate_valid_key(7)
