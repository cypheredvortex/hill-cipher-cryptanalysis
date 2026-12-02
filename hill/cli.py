"""Command-Line Interface for Hill Cipher & Known-Plaintext Cryptanalysis."""
import argparse
import json
from pathlib import Path
from typing import List
from hill.experiments import (
    run_dependency_experiment,
    run_pairs_needed_experiment,
    run_performance_experiment,
    run_probability_experiment,
)
from hill.hill_cipher import decrypt, encrypt, generate_known_pairs, normalize_text
from hill.key_generator import generate_valid_key
from hill.known_plaintext import known_plaintext_attack
from hill.matrix import determinant, is_invertible_mod
from hill.modular import gcd


def format_matrix(M: List[List[int]]) -> str:
    return "\n".join("  [" + " ".join(f"{v:2d}" for v in row) + "]" for row in M)


def parse_matrix_str(s: str, n: int) -> List[List[int]]:
    vals = [int(x.strip()) for x in s.replace(";", ",").split(",") if x.strip()]
    if len(vals) != n * n:
        raise ValueError(f"Expected {n*n} integers for a {n}x{n} matrix, got {len(vals)}.")
    return [vals[i * n : (i + 1) * n] for i in range(n)]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hill-cli",
        description="Chiffre de Hill (n=2..6) : Chiffrement, Attaque à Clair Connu & Expérimentations",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # 1. keygen
    p_key = sub.add_parser("keygen", help="Générer une matrice secrète valide modulo 26")
    p_key.add_argument("-n", type=int, required=True, choices=[2, 3, 4, 5, 6])
    p_key.add_argument("--seed", type=int, default=None)

    # 2. encrypt
    p_enc = sub.add_parser("encrypt", help="Chiffrer un texte clair")
    p_enc.add_argument("-n", type=int, required=True, choices=[2, 3, 4, 5, 6])
    p_enc.add_argument("--key", type=str, required=True, help="Coefficients séparés par des virgules (ligne par ligne)")
    p_enc.add_argument("--text", type=str, required=True)

    # 3. decrypt
    p_dec = sub.add_parser("decrypt", help="Déchiffrer un texte chiffré")
    p_dec.add_argument("-n", type=int, required=True, choices=[2, 3, 4, 5, 6])
    p_dec.add_argument("--key", type=str, required=True)
    p_dec.add_argument("--text", type=str, required=True)

    # 4 & 5. attack (can run from plaintext/ciphertext or generated key)
    p_att = sub.add_parser("attack", help="Exécuter une attaque à clair connu")
    p_att.add_argument("-n", type=int, required=True, choices=[2, 3, 4, 5, 6])
    p_att.add_argument("--plaintext", type=str, required=True)
    p_att.add_argument("--ciphertext", type=str, required=True)
    p_att.add_argument("--strategy", choices=["exhaustive", "random"], default="exhaustive")
    p_att.add_argument("--max-combos", type=int, default=50000)
    p_att.add_argument("--export", type=str, default=None, help="Chemin JSON pour exporter le résultat")

    # 10 & 11. experiments
    p_exp = sub.add_parser("experiments", help="Lancer la campagne expérimentale reproductible")
    p_exp.add_argument("--seed", type=int, default=42)
    p_exp.add_argument("--trials", type=int, default=200)
    p_exp.add_argument("--out-dir", type=str, default="results/csv")

    return parser


def main(argv=None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "keygen":
        K = generate_valid_key(args.n, seed=args.seed)
        det = determinant(K)
        print(f"Clé valide générée (n={args.n}) :")
        print(format_matrix(K))
        print(f"det(K) = {det} | det(K) mod 26 = {det % 26} | gcd(det(K), 26) = {gcd(det % 26, 26)}")

    elif args.command == "encrypt":
        K = parse_matrix_str(args.key, args.n)
        if not is_invertible_mod(K, 26):
            raise SystemExit("Erreur : la clé fournie n'est pas inversible modulo 26.")
        ct = encrypt(args.text, K)
        print(f"Texte normalisé : {normalize_text(args.text)}")
        print(f"Texte chiffré   : {ct}")

    elif args.command == "decrypt":
        K = parse_matrix_str(args.key, args.n)
        pt = decrypt(args.text, K)
        print(f"Texte déchiffré : {pt}")

    elif args.command == "attack":
        p_clean = normalize_text(args.plaintext)
        c_clean = normalize_text(args.ciphertext)
        if len(p_clean) != len(c_clean) or len(p_clean) % args.n != 0:
            raise SystemExit("Erreur : les textes clair et chiffré doivent avoir la même longueur multiple de n.")
        p_blocks = [[ord(ch) - 65 for ch in p_clean[i : i + args.n]] for i in range(0, len(p_clean), args.n)]
        c_blocks = [[ord(ch) - 65 for ch in c_clean[i : i + args.n]] for i in range(0, len(c_clean), args.n)]
        pairs = list(zip(p_blocks, c_blocks))

        res = known_plaintext_attack(args.n, pairs, max_combinations=args.max_combos, strategy=args.strategy)
        print(f"=== Résultat de l'attaque (Statut : {res.status}) ===")
        print(f"Explication : {res.explanation}")
        print(f"Combinaisons testées : {res.combinations_tested}")
        if res.rejected_reasons:
            print("Sélections rejetées (extrait) :")
            for r in res.rejected_reasons:
                print(f"  - {r}")
        if res.P_matrix is not None and res.C_matrix is not None:
            print("Matrice P retenue (blocs colonnes) :")
            print(format_matrix(res.P_matrix))
            print(f"det(P) = {res.det_P} | gcd(det(P), 26) = {res.gcd_det_26}")
            print("Matrice C correspondante :")
            print(format_matrix(res.C_matrix))
        if res.recovered_key is not None:
            print("Clé secrète K retrouvée :")
            print(format_matrix(res.recovered_key))
        if args.export:
            Path(args.export).parent.mkdir(parents=True, exist_ok=True)
            with open(args.export, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "status": res.status,
                        "recovered_key": res.recovered_key,
                        "det_P": res.det_P,
                        "gcd_det_26": res.gcd_det_26,
                        "combinations_tested": res.combinations_tested,
                        "explanation": res.explanation,
                    },
                    f,
                    indent=2,
                )
            print(f"Résultat exporté vers {args.export}")

    elif args.command == "experiments":
        out = Path(args.out_dir)
        print(f"Exécution des expériences (seed={args.seed}, trials={args.trials})...")
        run_probability_experiment(trials=args.trials * 10, seed=args.seed, out_dir=out)
        run_pairs_needed_experiment(trials=args.trials, seed=args.seed, out_dir=out)
        run_performance_experiment(trials=args.trials, seed=args.seed, out_dir=out)
        run_dependency_experiment(seed=args.seed, out_dir=out)
        print(f"Campagne terminée. CSV enregistrés dans {out}/")
