# Approfondissements : Attaque à Chiffré Seul et Comparaison avec le Chiffrement Affine

## 1. Attaque à chiffré seul (Ciphertext-Only Attack)
Sans texte clair connu, l'attaquant ne peut plus résoudre directement $C = KP \bmod 26$. La diffusion sur $n$ caractères aplatit les fréquences des lettres individuelles. Pour $n=2$, une attaque fréquentielle sur les digrammes ou une recherche ligne par ligne de $K^{-1}$ via l'indice de coïncidence ($26^2 = 676$ vecteurs par ligne) reste réalisable. Dès $n \ge 4$, l'espace des clés $|GL_n(\mathbb{Z}/26\mathbb{Z})|$ dépasse $10^{22}$ (et atteint $\approx 4,4 \times 10^{50}$ pour $n=6$), rendant l'attaque impraticable sur des textes courts.

## 2. Comparaison synthétique : Chiffrement Affine vs Chiffrement de Hill
| Critère | Chiffrement Affine ($E(x) = ax + b \bmod 26$) | Chiffrement de Hill ($C = KP \bmod 26$) |
| :--- | :--- | :--- |
| **Dimension** | Scalaire ($n=1$) avec translation | Vectorielle par blocs de dimension $n$ |
| **Inversibilité** | $\gcd(a, 26) = 1$ | $\gcd(\det(K), 26) = 1$ |
| **Espace des clés** | $12 \times 26 = 312$ clés | $26^{n^2} \prod_{i=1}^n (1-2^{-i})(1-13^{-i})$ |
| **Clairs connus requis** | 2 lettres distinctes avec $\gcd(p_1 - p_2, 26) = 1$ | $n$ blocs colonnes avec $\gcd(\det(P), 26) = 1$ |
