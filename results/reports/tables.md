# Tableaux de Synthèse Expérimentale (Graine = 42)

## 1. Probabilité d'inversibilité modulo 26
| n | trials | theoretical_prob | empirical_prob | abs_error |
| --- | --- | --- | --- | --- |
| 2.0 | 5000.0 | 0.344106 | 0.3398 | 0.004306 |
| 3.0 | 5000.0 | 0.300955 | 0.287 | 0.013955 |
| 4.0 | 5000.0 | 0.282136 | 0.2782 | 0.003936 |
| 5.0 | 5000.0 | 0.273318 | 0.2726 | 0.000718 |
| 6.0 | 5000.0 | 0.269048 | 0.2732 | 0.004152 |

## 2. Nombre moyen de couples nécessaires (Blocs uniformes vs Texte naturel)
### Blocs uniformes
| n | count | mean | median | std |
| --- | --- | --- | --- | --- |
| 2.0 | 100.0 | 3.4 | 3.0 | 1.303 |
| 3.0 | 100.0 | 4.36 | 4.0 | 1.396 |
| 4.0 | 100.0 | 5.73 | 5.0 | 1.757 |
| 5.0 | 100.0 | 6.44 | 6.0 | 1.479 |
| 6.0 | 100.0 | 7.71 | 7.0 | 1.748 |

### Blocs issus de texte naturel
| n | count | mean | median | std |
| --- | --- | --- | --- | --- |
| 2.0 | 100.0 | 3.8 | 3.0 | 1.896 |
| 3.0 | 100.0 | 4.28 | 4.0 | 1.621 |
| 4.0 | 100.0 | 6.09 | 5.0 | 2.483 |
| 5.0 | 100.0 | 6.28 | 6.0 | 1.443 |
| 6.0 | 100.0 | 7.46 | 7.0 | 1.514 |

## 3. Temps d'exécution moyens (ms)
| n | det_ms | inv_ms | attack_ms | combinations_tested |
| --- | --- | --- | --- | --- |
| 2.0 | 0.0032 | 0.0507 | 0.3382 | 3.94 |
| 3.0 | 0.0051 | 0.1258 | 0.6573 | 5.29 |
| 4.0 | 0.0187 | 0.2915 | 1.2688 | 7.05 |
| 5.0 | 0.0309 | 0.9099 | 2.3321 | 9.1 |
| 6.0 | 0.0477 | 1.8328 | 4.448 | 17.4 |

## 4. Scénarios de dépendance algébrique
| scenario | det_Z | gcd_det_26 | rank_mod_2 | rank_mod_13 | classification | attack_status |
| --- | --- | --- | --- | --- | --- | --- |
| 1_invertible_mod_26 | 1.0 | 1.0 | 2 | 2 | INVERTIBLE_MOD_26 | KEY_RECOVERED |
| 2_indep_Z_not_mod_26 | 2.0 | 2.0 | 1 | 2 | DEPENDENT_MOD_2_ONLY | AMBIGUOUS_KEY |
| 3_dependent_mod_2 | 2.0 | 2.0 | 1 | 2 | DEPENDENT_MOD_2_ONLY | AMBIGUOUS_KEY |
| 4_dependent_mod_13 | 0.0 | 26.0 | 1 | 1 | DEPENDENT_OVER_Z | AMBIGUOUS_KEY |
| 5_dependent_mod_26 | 0.0 | 26.0 | 1 | 1 | DEPENDENT_OVER_Z | AMBIGUOUS_KEY |
| 6_insufficient_single_block | nan | nan | 1 | 1 | UNDERDETERMINED_SYSTEM | INSUFFICIENT_INFO |
