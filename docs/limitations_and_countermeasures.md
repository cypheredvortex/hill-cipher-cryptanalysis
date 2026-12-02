# Analyse Critique, Limites et Contre-mesures

## 1. Limites structurelles du chiffre de Hill
- **Vulnérabilité à l'attaque à clair connu (KPA) :** La linéarité stricte $C = KP \bmod 26$ permet de retrouver intégralement la clé dès que $n$ blocs colonnes indépendants modulo 26 sont connus.
- **Préservation du vecteur nul :** $K \cdot 0 = 0$, ce qui trahit immédiatement tout bloc composé uniquement de `A`.
- **Absence d'effet avalanche inter-blocs (mode ECB naturel) :** Deux blocs clairs identiques produisent toujours le même bloc chiffré si la clé est réutilisée sans chaînage.

## 2. Contre-mesures théoriques et recommandations modernes
- **Améliorations historiques :** Ajout d'un vecteur de translation (chiffrement de Hill affine $C = KP + B \bmod 26$), chaînage des blocs (mode CBC) et renouvellement fréquent des clés.
- **Standard moderne recommandé :** Abandonner les chiffrements linéaires sur petits anneaux au profit de chiffrements par blocs modernes non linéaires (ex. **AES-GCM** ou **ChaCha20-Poly1305**), combinant substitution non linéaire (S-boxes), diffusion et authentification intégrée.
