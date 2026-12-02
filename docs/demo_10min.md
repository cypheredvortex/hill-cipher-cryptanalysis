# Plan de Démonstration (10 minutes)

1. **Introduction & Cadre mathématique (2 min)** : Présentation de $C = KP \bmod 26$ et de la condition $\gcd(\det(P), 26) = 1$ via le théorème chinois des restes.
2. **Démonstration CLI en direct (4 min)** :
   - Génération d'une clé $n=3$ : `python main.py keygen -n 3 --seed 42`
   - Chiffrement d'un message et attaque à clair connu : `python main.py attack -n 3 ...`
   - Illustration du rejet automatique d'une sélection singulière modulo 2 ou modulo 13.
3. **Résultats expérimentaux (2 min 30)** : Analyse des courbes `probability_vs_n.png`, `pairs_needed.png` et `performance_vs_n.png`.
4. **Analyse critique & Contre-mesures (1 min 30)** : Vulnérabilité intrinsèque de la linéarité et transition vers les standards modernes (AES).
