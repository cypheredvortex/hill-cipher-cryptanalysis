import pytest
from hill.modular import extended_gcd, gcd, is_coprime, mod_inverse


def test_gcd_and_coprime():
    assert gcd(48, 18) == 6
    assert gcd(-26, 13) == 13
    assert gcd(0, 7) == 7
    assert is_coprime(15, 26) is True
    assert is_coprime(14, 26) is False


def test_extended_gcd_bezout():
    for a, b in [(15, 26), (17, 26), (120, 23), (-19, 26)]:
        g, x, y = extended_gcd(a, b)
        assert g == gcd(a, b)
        assert a * x + b * y == g


def test_mod_inverse():
    for a in range(26):
        if is_coprime(a, 26):
            inv = mod_inverse(a, 26)
            assert (a * inv) % 26 == 1
        else:
            with pytest.raises(ValueError):
                mod_inverse(a, 26)
