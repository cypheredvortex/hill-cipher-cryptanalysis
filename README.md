# Chiffre de Hill : Attaque à Clair Connu ($n \in \{2, 3, 4, 5, 6\}$)

Projet universitaire complet de cryptographie classique, d'algèbre modulaire exacte sur $\mathbb{Z}/26\mathbb{Z}$ et de cryptanalyse par attaque à clair connu (*Known-Plaintext Attack*).

## Architecture du projet
- `hill/` : Bibliothèque d'algèbre modulaire (`modular.py`, `matrix.py`, `linsolve.py`), générateur de clés (`key_generator.py`), chiffrement/déchiffrement (`hill_cipher.py`), moteur d'attaque (`known_plaintext.py`), extension affine (`affine.py`) et interface CLI (`cli.py`).
- `tests/` : Suite complète de tests unitaires et d'intégration (`pytest`).
- `experiments/` : Scripts reproductibles de mesure de probabilité, performance et dépendance algébrique, ainsi que `make_figures.py`.
- `results/` : Données CSV horodatées (`.csv` + `.meta.json`), graphiques haute résolution (`figures/`) et rapports de synthèse (`reports/`).
- `docs/` : Fondements mathématiques, spécification technique, méthodologie expérimentale, limites/contre-mesures, étude chiffré-seul/affine et trame de soutenance de 10 minutes.

## Installation et exécution
```bash
pip install -r requirements.txt
pytest -v
python main.py --help
```
