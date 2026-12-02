from hill.hill_cipher import decrypt, encrypt, generate_known_pairs
from hill.key_generator import generate_valid_key
from hill.known_plaintext import known_plaintext_attack


def test_full_end_to_end_pipeline():
    for n in [2, 3, 4, 5, 6]:
        secret_key = generate_valid_key(n, seed=777 * n)
        intercepted_pt = "SCIENTIFICEXPERIMENTATIONANDMODULARALGEBRACRYPTANALYSIS"
        intercepted_ct = encrypt(intercepted_pt, secret_key)
        pairs = generate_known_pairs(intercepted_pt, secret_key)

        result = known_plaintext_attack(n, pairs)
        assert result.status == "KEY_RECOVERED"
        assert result.recovered_key == secret_key
        assert decrypt(intercepted_ct, result.recovered_key) == decrypt(intercepted_ct, secret_key)
