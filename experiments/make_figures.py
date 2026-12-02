"""Regenerate all publication-quality figures directly from results/csv/*.csv."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CSV_DIR = Path("results/csv")
FIG_DIR = Path("results/figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)


def plot_probability():
    df = pd.read_csv(CSV_DIR / "probability.csv")
    plt.figure(figsize=(8, 4.8))
    plt.plot(df["n"], df["theoretical_prob"], "o--", linewidth=2, label="Théorique (CRT)")
    plt.plot(df["n"], df["empirical_prob"], "s-", linewidth=2, label="Expérimentale")
    plt.title("Probabilité d'inversibilité modulo 26 d'une matrice aléatoire n × n")
    plt.xlabel("Dimension n")
    plt.ylabel("Probabilité P(gcd(det(M), 26) = 1)")
    plt.xticks(df["n"])
    plt.ylim(0, 0.6)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG_DIR / "probability_vs_n.png", dpi=150)
    plt.close()


def plot_pairs_needed():
    df_u = pd.read_csv(CSV_DIR / "pairs_needed_uniform.csv")
    df_t = pd.read_csv(CSV_DIR / "pairs_needed_text.csv")
    df_u = df_u[df_u["success"] == 1]
    df_t = df_t[df_t["success"] == 1]

    grp_u = df_u.groupby("n")["pairs_available_needed"].agg(["mean", "std"]).reset_index()
    grp_t = df_t.groupby("n")["pairs_available_needed"].agg(["mean", "std"]).reset_index()

    plt.figure(figsize=(8, 4.8))
    plt.errorbar(grp_u["n"], grp_u["mean"], yerr=grp_u["std"], fmt="o-", capsize=4, label="Blocs aléatoires uniformes")
    plt.errorbar(grp_t["n"], grp_t["mean"], yerr=grp_t["std"], fmt="s--", capsize=4, label="Blocs issus de texte naturel")
    plt.plot(grp_u["n"], grp_u["n"], ":", color="gray", label="Minimum théorique (n blocs)")
    plt.title("Nombre moyen de couples clair-chiffré disponibles nécessaires")
    plt.xlabel("Dimension n")
    plt.ylabel("Nombre de couples disponibles requis")
    plt.xticks(grp_u["n"])
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG_DIR / "pairs_needed.png", dpi=150)
    plt.close()

    # Distribution boxplot for natural text vs uniform
    plt.figure(figsize=(9, 4.8))
    dims = sorted(df_u["n"].unique())
    data_u = [df_u[df_u["n"] == d]["pairs_available_needed"].values for d in dims]
    data_t = [df_t[df_t["n"] == d]["pairs_available_needed"].values for d in dims]
    pos_u = [d - 0.15 for d in dims]
    pos_t = [d + 0.15 for d in dims]
    bp1 = plt.boxplot(data_u, positions=pos_u, widths=0.25, patch_artist=True)
    bp2 = plt.boxplot(data_t, positions=pos_t, widths=0.25, patch_artist=True)
    for patch in bp1["boxes"]:
        patch.set_facecolor("#4C72B0")
    for patch in bp2["boxes"]:
        patch.set_facecolor("#DD8452")
    plt.plot([], [], color="#4C72B0", lw=6, label="Uniforme")
    plt.plot([], [], color="#DD8452", lw=6, label="Texte naturel")
    plt.xticks(dims, [str(d) for d in dims])
    plt.title("Distribution du nombre de couples nécessaires selon la dimension n")
    plt.xlabel("Dimension n")
    plt.ylabel("Couples disponibles nécessaires")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG_DIR / "pairs_needed_distribution.png", dpi=150)
    plt.close()


def plot_performance():
    df = pd.read_csv(CSV_DIR / "performance.csv")
    grp = df.groupby("n")[["det_ms", "inv_ms", "attack_ms"]].mean().reset_index()

    plt.figure(figsize=(8, 4.8))
    plt.plot(grp["n"], grp["det_ms"], "o-", label="Déterminant exact (ms)")
    plt.plot(grp["n"], grp["inv_ms"], "s-", label="Inversion modulaire (ms)")
    plt.plot(grp["n"], grp["attack_ms"], "^-", label="Attaque complète KPA (ms)")
    plt.title("Temps d'exécution moyen en fonction de la dimension n")
    plt.xlabel("Dimension n")
    plt.ylabel("Temps moyen (ms)")
    plt.xticks(grp["n"])
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG_DIR / "performance_vs_n.png", dpi=150)
    plt.close()


def plot_dependency():
    df = pd.read_csv(CSV_DIR / "dependency_scenarios.csv")
    counts = df["attack_status"].value_counts()
    plt.figure(figsize=(7.5, 4.2))
    counts.plot(kind="bar", color=["#55A868", "#C44E52", "#8172B3"])
    plt.title("Issues de l'attaque selon les 6 scénarios de dépendance algébrique")
    plt.xlabel("Statut retourné par le moteur KPA")
    plt.ylabel("Nombre de scénarios")
    plt.xticks(rotation=15)
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "dependency_classification.png", dpi=150)
    plt.close()


if __name__ == "__main__":
    plot_probability()
    plot_pairs_needed()
    plot_performance()
    plot_dependency()
    print("All figures regenerated in results/figures/.")
