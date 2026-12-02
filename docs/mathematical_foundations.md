# Fondements Mathématiques du Chiffre de Hill et de son Inversion

## 1. Structure algébrique et convention matricielle
L'alphabet latin standard de 26 lettres est identifié à l'anneau commutatif $\mathbb{Z}/26\mathbb{Z}$ via la bijection $A \mapsto 0, B \mapsto 1, \dots, Z \mapsto 25$.
Un bloc de $n$ lettres claires est représenté par un vecteur colonne $p \in (\mathbb{Z}/26\mathbb{Z})^n$. Pour une matrice clé $K \in M_n(\mathbb{Z}/26\mathbb{Z})$ et $k$ blocs regroupés en colonnes dans $P \in M_{n \times k}(\mathbb{Z}/26\mathbb{Z})$, le chiffrement s'écrit :
$$C \equiv K \times P \pmod{26}$$

## 2. Condition d'inversibilité dans $M_n(\mathbb{Z}/26\mathbb{Z})$
Dans un anneau commutatif unitaire $R$, une matrice carrée $M \in M_n(R)$ est inversible ($M \in GL_n(R)$) si et seulement si son déterminant est une unité de $R$ ($\det(M) \in R^\times$).
Pour $R = \mathbb{Z}/26\mathbb{Z}$, les unités sont les entiers premiers avec $26$ :
$$\gcd(\det(M), 26) = 1$$
Lorsqu'elle existe, l'inverse modulaire s'obtient exactement par la formule de la matrice adjointe (transposée de la comatrice) :
$$M^{-1} \equiv (\det(M))^{-1} \cdot \operatorname{adj}(M) \pmod{26}$$

## 3. Théorème Chinois des Restes (CRT) et décomposition $\mathbb{Z}/26\mathbb{Z} \cong \mathbb{Z}/2\mathbb{Z} \times \mathbb{Z}/13\mathbb{Z}$
Comme $26 = 2 \times 13$ avec $\gcd(2, 13) = 1$, le théorème chinois des restes induit un isomorphisme d'anneaux :
$$M_n(\mathbb{Z}/26\mathbb{Z}) \cong M_n(\mathbb{F}_2) \times M_n(\mathbb{F}_{13})$$
Par conséquent, une matrice $P$ est inversible modulo $26$ si et seulement si elle est simultanément inversible sur le corps fini $\mathbb{F}_2$ ($\det(P) \not\equiv 0 \pmod 2$) et sur $\mathbb{F}_{13}$ ($\det(P) \not\equiv 0 \pmod{13}$).
La probabilité qu'une matrice uniformément tirée dans $M_n(\mathbb{Z}/26\mathbb{Z})$ soit inversible vaut donc :
$$\mathbb{P}(\gcd(\det(P), 26) = 1) = \prod_{i=1}^{n} \left(1 - \frac{1}{2^i}\right)\left(1 - \frac{1}{13^i}\right)$$
