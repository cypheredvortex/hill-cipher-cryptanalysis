# Méthodologie Expérimentale et Reproductibilité

Chaque expérience est pilotée par une graine pseudo-aléatoire (`seed`) explicite et exporte systématiquement :
1. Un fichier de données brutes au format CSV (`results/csv/*.csv`).
2. Un fichier compagnon de métadonnées (`*.csv.meta.json`) consignant l'horodatage UTC, la version du programme, la graine aléatoire et les paramètres d'exécution.
3. Un script autonome (`experiments/make_figures.py`) permettant de régénérer l'intégralité des graphiques dans `results/figures/` sans relancer les simulations.
