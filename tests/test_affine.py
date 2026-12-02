from hill.affine import affine_decrypt, affine_encrypt


def test_affine_roundtrip():
    msg = "CRYPTANALYSE"
    ct = affine_encrypt(msg, 5, 8)
    assert affine_decrypt(ct, 5, 8) == msg
