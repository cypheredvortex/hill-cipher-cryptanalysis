# Spécification Technique et Architecture A/B

## 1. Répartition des responsabilités
- **Partie A (`hill/modular.py`, `hill/matrix.py`, `hill/linsolve.py`)** : Arithmétique modulaire exacte (Euclide, Euclide étendu, inverse modulaire), calcul exact du déterminant en entiers (Bareiss sans fraction pour $n \ge 4$), mineurs, comatrice, adjointe, inversion modulaire dans $GL_n(\mathbb{Z}/26\mathbb{Z})$ et classification de rang sur $\mathbb{F}_2$ et $\mathbb{F}_{13}$.
- **Partie B (`hill/key_generator.py`, `hill/hill_cipher.py`, `hill/known_plaintext.py`, `hill/experiments.py`)** : Génération reproductible de clés valides, normalisation/découpage/chiffrement/déchiffrement, moteur d'attaque à clair connu avec détection d'incohérences et d'ambiguïtés, et campagnes expérimentales.

## 2. États de sortie de l'attaque à clair connu
- `KEY_RECOVERED` : Une sous-matrice $P$ inversible modulo 26 a été trouvée et la clé $K = C P^{-1} \bmod 26$ est validée par rechiffrement sur 100 % des couples.
- `INCONSISTENT_PAIRS` : Deux blocs clairs identiques produisent des chiffrés différents, ou la clé trouvée contredit d'autres couples.
- `INSUFFICIENT_INFO` : Moins de $n$ blocs distincts disponibles.
- `AMBIGUOUS_KEY` : Le rang global modulo 2 ou modulo 13 est strictement inférieur à $n$ ; plusieurs clés sont compatibles.
- `NO_INVERTIBLE_SELECTION` : Aucune combinaison testée n'a produit $\gcd(\det(P), 26) = 1$ dans la limite de calcul fixée.
