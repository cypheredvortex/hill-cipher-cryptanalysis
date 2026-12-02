"""Graphical User Interface (Tkinter) for Hill Cipher & Known-Plaintext Attack."""
import json
from pathlib import Path
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from hill.experiments import (
    run_dependency_experiment,
    run_pairs_needed_experiment,
    run_performance_experiment,
    run_probability_experiment,
)
from hill.hill_cipher import decrypt, encrypt, normalize_text
from hill.key_generator import generate_valid_key
from hill.known_plaintext import known_plaintext_attack
from hill.matrix import determinant, is_invertible_mod
from hill.modular import gcd


def format_matrix_str(M) -> str:
    return "\n".join("  [ " + "  ".join(f"{v:2d}" for v in row) + " ]" for row in M)


class HillCipherGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Chiffre de Hill (n = 2..6) — Démonstration & Cryptanalyse à Clair Connu")
        self.geometry("1040x740")
        self.minsize(920, 650)

        self.current_key = None
        self._build_styles()
        self._build_header()
        self._build_tabs()

    def _build_styles(self):
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Header.TLabel", font=("Segoe UI", 15, "bold"), foreground="#1B365D")
        style.configure("SubHeader.TLabel", font=("Segoe UI", 10), foreground="#4A5568")
        style.configure("Section.TLabelframe.Label", font=("Segoe UI", 10, "bold"), foreground="#1B365D")
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))

    def _build_header(self):
        header = ttk.Frame(self, padding=(15, 10))
        header.pack(fill="x")
        ttk.Label(
            header,
            text="Chiffre de Hill : Cryptographie Modulaire & Attaque à Clair Connu",
            style="Header.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            header,
            text="Anneau Z/26Z (A=0..Z=25) | Convention vecteurs colonnes : C = K × P (mod 26) | Condition : gcd(det(P), 26) = 1",
            style="SubHeader.TLabel",
        ).pack(anchor="w")
        ttk.Separator(self, orient="horizontal").pack(fill="x", pady=(4, 0))

    def _build_tabs(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=10)

        self.tab_cipher = ttk.Frame(self.notebook, padding=10)
        self.tab_attack = ttk.Frame(self.notebook, padding=10)
        self.tab_exp = ttk.Frame(self.notebook, padding=10)

        self.notebook.add(self.tab_cipher, text="  1. Clés & Chiffrement  ")
        self.notebook.add(self.tab_attack, text="  2. Attaque à Clair Connu (KPA)  ")
        self.notebook.add(self.tab_exp, text="  3. Expérimentations & Graphiques  ")

        self._build_tab_cipher()
        self._build_tab_attack()
        self._build_tab_experiments()

    # -------------------------------------------------------------------------
    # TAB 1: KEYGEN, ENCRYPT, DECRYPT
    # -------------------------------------------------------------------------
    def _build_tab_cipher(self):
        top = ttk.LabelFrame(self.tab_cipher, text="Génération et Validation de la Matrice Secrète K", style="Section.TLabelframe", padding=10)
        top.pack(fill="x", pady=(0, 10))

        ctrl = ttk.Frame(top)
        ctrl.pack(fill="x")

        ttk.Label(ctrl, text="Dimension n :").pack(side="left")
        self.var_n_cipher = tk.IntVar(value=3)
        cb_n = ttk.Combobox(ctrl, textvariable=self.var_n_cipher, values=[2, 3, 4, 5, 6], width=4, state="readonly")
        cb_n.pack(side="left", padx=(5, 15))

        ttk.Label(ctrl, text="Graine (seed) :").pack(side="left")
        self.var_seed_cipher = tk.StringVar(value="42")
        ttk.Entry(ctrl, textvariable=self.var_seed_cipher, width=10).pack(side="left", padx=(5, 15))

        ttk.Button(ctrl, text="Générer une clé valide", style="Accent.TButton", command=self._on_generate_key).pack(side="left", padx=5)
        ttk.Button(ctrl, text="Valider la clé saisie", command=self._on_validate_manual_key).pack(side="left", padx=5)
        ttk.Button(ctrl, text="Transférer vers l'onglet Attaque ->", command=self._on_transfer_to_attack).pack(side="right")

        key_body = ttk.Frame(top)
        key_body.pack(fill="x", pady=(10, 0))

        left_k = ttk.Frame(key_body)
        left_k.pack(side="left", fill="both", expand=True)
        ttk.Label(left_k, text="Matrice K (coefficients séparés par virgules ou espaces, ligne par ligne) :").pack(anchor="w")
        self.txt_key = tk.Text(left_k, height=6, width=42, font=("Consolas", 11))
        self.txt_key.pack(fill="x", pady=4)

        right_k = ttk.Frame(key_body)
        right_k.pack(side="left", fill="both", expand=True, padx=(15, 0))
        ttk.Label(right_k, text="Propriétés algébriques dans GL_n(Z/26Z) :").pack(anchor="w")
        self.lbl_key_info = tk.Label(
            right_k,
            text="Aucune clé générée.",
            justify="left",
            anchor="nw",
            bg="#F7FAFC",
            relief="solid",
            bd=1,
            padx=10,
            pady=8,
            font=("Consolas", 10),
        )
        self.lbl_key_info.pack(fill="both", expand=True, pady=4)

        # Encryption / Decryption Frame
        ed_frame = ttk.LabelFrame(self.tab_cipher, text="Chiffrement et Déchiffrement par Blocs Colonnes", style="Section.TLabelframe", padding=10)
        ed_frame.pack(fill="both", expand=True)

        ttk.Label(ed_frame, text="Texte d'entrée (lettres A-Z, normalisation automatique) :").pack(anchor="w")
        self.txt_plain = scrolledtext.ScrolledText(ed_frame, height=4, font=("Consolas", 11))
        self.txt_plain.insert("1.0", "ATTACKATDAWNWITHFULLMATHEMATICALRIGOR")
        self.txt_plain.pack(fill="x", pady=4)

        btns = ttk.Frame(ed_frame)
        btns.pack(fill="x", pady=5)
        ttk.Button(btns, text="Chiffrer (C = K × P mod 26)", style="Accent.TButton", command=self._on_encrypt).pack(side="left", padx=(0, 10))
        ttk.Button(btns, text="Déchiffrer (P = K⁻¹ × C mod 26)", command=self._on_decrypt).pack(side="left")

        ttk.Label(ed_frame, text="Résultat (Texte chiffré / déchiffré) :").pack(anchor="w", pady=(6, 0))
        self.txt_cipher_out = scrolledtext.ScrolledText(ed_frame, height=4, font=("Consolas", 11))
        self.txt_cipher_out.pack(fill="both", expand=True, pady=4)

        self._on_generate_key()

    def _parse_key_from_box(self):
        n = int(self.var_n_cipher.get())
        raw = self.txt_key.get("1.0", "end").replace("[", " ").replace("]", " ").replace(";", " ").replace(",", " ")
        tokens = [t for t in raw.split() if t]
        if len(tokens) != n * n:
            raise ValueError(f"Il faut exactement {n*n} entiers pour une matrice {n}x{n} (trouvé : {len(tokens)}).")
        vals = [int(t) % 26 for t in tokens]
        return [vals[i * n : (i + 1) * n] for i in range(n)]

    def _display_key_properties(self, K):
        det = determinant(K)
        g = gcd(det % 26, 26)
        inv = g == 1
        status = "VALIDE (Inversible mod 26)" if inv else "INVALIDE (Non inversible mod 26)"
        color = "#E6FFFA" if inv else "#FFF5F5"
        fg = "#234E52" if inv else "#9B2C2C"
        self.lbl_key_info.config(
            bg=color,
            fg=fg,
            text=(
                f"Statut         : {status}\n"
                f"det(K) dans Z  : {det}\n"
                f"det(K) mod 26  : {det % 26}\n"
                f"gcd(det, 26)   : {g}\n"
                f"Inversible Z/2Z  : {'Oui' if det % 2 != 0 else 'Non'}\n"
                f"Inversible Z/13Z : {'Oui' if det % 13 != 0 else 'Non'}"
            ),
        )

    def _on_generate_key(self):
        try:
            n = int(self.var_n_cipher.get())
            seed_txt = self.var_seed_cipher.get().strip()
            seed = int(seed_txt) if seed_txt else None
            K = generate_valid_key(n, seed=seed)
            self.current_key = K
            self.txt_key.delete("1.0", "end")
            self.txt_key.insert("1.0", "\n".join(" ".join(f"{v:2d}" for v in row) for row in K))
            self._display_key_properties(K)
        except Exception as e:
            messagebox.showerror("Erreur de génération", str(e))

    def _on_validate_manual_key(self):
        try:
            K = self._parse_key_from_box()
            self.current_key = K
            self._display_key_properties(K)
        except Exception as e:
            messagebox.showerror("Matrice invalide", str(e))

    def _on_encrypt(self):
        try:
            K = self._parse_key_from_box()
            if not is_invertible_mod(K, 26):
                raise ValueError("La matrice K n'est pas inversible modulo 26 (gcd(det(K), 26) != 1).")
            pt = self.txt_plain.get("1.0", "end").strip()
            ct = encrypt(pt, K)
            self.txt_cipher_out.delete("1.0", "end")
            self.txt_cipher_out.insert("1.0", ct)
        except Exception as e:
            messagebox.showerror("Erreur de chiffrement", str(e))

    def _on_decrypt(self):
        try:
            K = self._parse_key_from_box()
            ct = self.txt_plain.get("1.0", "end").strip()
            pt = decrypt(ct, K)
            self.txt_cipher_out.delete("1.0", "end")
            self.txt_cipher_out.insert("1.0", pt)
        except Exception as e:
            messagebox.showerror("Erreur de déchiffrement", str(e))

    def _on_transfer_to_attack(self):
        try:
            K = self._parse_key_from_box()
            pt_raw = normalize_text(self.txt_plain.get("1.0", "end"))
            ct_raw = normalize_text(self.txt_cipher_out.get("1.0", "end"))
            if not ct_raw:
                ct_raw = encrypt(pt_raw, K)
            n = len(K)
            # Align padded plaintext with ciphertext
            rem = len(pt_raw) % n
            if rem != 0:
                pt_raw += "X" * (n - rem)
            self.var_n_attack.set(n)
            self.txt_att_plain.delete("1.0", "end")
            self.txt_att_plain.insert("1.0", pt_raw)
            self.txt_att_cipher.delete("1.0", "end")
            self.txt_att_cipher.insert("1.0", ct_raw)
            self.notebook.select(self.tab_attack)
        except Exception as e:
            messagebox.showerror("Transfert impossible", str(e))

    # -------------------------------------------------------------------------
    # TAB 2: KNOWN-PLAINTEXT ATTACK (KPA)
    # -------------------------------------------------------------------------
    def _build_tab_attack(self):
        ctrl = ttk.LabelFrame(self.tab_attack, text="Paramètres & Scénarios de Démonstration", style="Section.TLabelframe", padding=10)
        ctrl.pack(fill="x", pady=(0, 8))

        row1 = ttk.Frame(ctrl)
        row1.pack(fill="x")

        ttk.Label(row1, text="Dimension n :").pack(side="left")
        self.var_n_attack = tk.IntVar(value=3)
        ttk.Combobox(row1, textvariable=self.var_n_attack, values=[2, 3, 4, 5, 6], width=4, state="readonly").pack(side="left", padx=(5, 15))

        ttk.Label(row1, text="Stratégie :").pack(side="left")
        self.var_strategy = tk.StringVar(value="exhaustive")
        ttk.Combobox(row1, textvariable=self.var_strategy, values=["exhaustive", "random"], width=12, state="readonly").pack(side="left", padx=(5, 15))

        ttk.Button(row1, text="Scénario 1 : Attaque nominale (n=3)", command=self._load_demo_nominal).pack(side="left", padx=4)
        ttk.Button(row1, text="Scénario 2 : Rejet blocs singuliers mod 2 (n=2)", command=self._load_demo_singular).pack(side="left", padx=4)
        ttk.Button(row1, text="Scénario 3 : Ambiguïté / Dépendance", command=self._load_demo_ambiguous).pack(side="left", padx=4)

        inputs = ttk.Frame(self.tab_attack)
        inputs.pack(fill="x", pady=4)

        f_p = ttk.Frame(inputs)
        f_p.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ttk.Label(f_p, text="Texte clair intercepté (P) :").pack(anchor="w")
        self.txt_att_plain = tk.Text(f_p, height=3, font=("Consolas", 10))
        self.txt_att_plain.pack(fill="x", pady=2)

        f_c = ttk.Frame(inputs)
        f_c.pack(side="left", fill="both", expand=True, padx=(6, 0))
        ttk.Label(f_c, text="Texte chiffré correspondant (C) :").pack(anchor="w")
        self.txt_att_cipher = tk.Text(f_c, height=3, font=("Consolas", 10))
        self.txt_att_cipher.pack(fill="x", pady=2)

        act_bar = ttk.Frame(self.tab_attack)
        act_bar.pack(fill="x", pady=6)
        ttk.Button(act_bar, text="LANCER L'ATTAQUE À CLAIR CONNU", style="Accent.TButton", command=self._on_run_attack).pack(side="left")
        ttk.Button(act_bar, text="Exporter le diagnostic (JSON)", command=self._on_export_attack).pack(side="right")

        res_frame = ttk.LabelFrame(self.tab_attack, text="Diagnostic Algébrique & Clé Retrouvée", style="Section.TLabelframe", padding=10)
        res_frame.pack(fill="both", expand=True)
        self.txt_attack_log = scrolledtext.ScrolledText(res_frame, font=("Consolas", 10), bg="#F8FAFC")
        self.txt_attack_log.pack(fill="both", expand=True)

        self.last_attack_result = None
        self._load_demo_nominal()

    def _load_demo_nominal(self):
        self.var_n_attack.set(3)
        self.txt_att_plain.delete("1.0", "end")
        self.txt_att_plain.insert("1.0", "ATTACKATDAWN")
        self.txt_att_cipher.delete("1.0", "end")
        self.txt_att_cipher.insert("1.0", "FKMFGULNCDPK")

    def _load_demo_singular(self):
        # K = [[5, 8], [17, 3]], blocks: [0,0] (AA), [2,0] (CA) -> singular; then [1,0] (BA), [0,1] (AB) -> invertible!
        self.var_n_attack.set(2)
        K = [[5, 8], [17, 3]]
        pt = "AACABAAB"
        ct = encrypt(pt, K)
        self.txt_att_plain.delete("1.0", "end")
        self.txt_att_plain.insert("1.0", pt)
        self.txt_att_cipher.delete("1.0", "end")
        self.txt_att_cipher.insert("1.0", ct)

    def _load_demo_ambiguous(self):
        self.var_n_attack.set(2)
        K = [[5, 8], [17, 3]]
        pt = "CAEACAEA"  # All blocks [2,0] and [4,0] -> rank mod 2 is 1 < 2
        ct = encrypt(pt, K)
        self.txt_att_plain.delete("1.0", "end")
        self.txt_att_plain.insert("1.0", pt)
        self.txt_att_cipher.delete("1.0", "end")
        self.txt_att_cipher.insert("1.0", ct)

    def _on_run_attack(self):
        try:
            n = int(self.var_n_attack.get())
            p_clean = normalize_text(self.txt_att_plain.get("1.0", "end"))
            c_clean = normalize_text(self.txt_att_cipher.get("1.0", "end"))
            if len(p_clean) != len(c_clean) or len(p_clean) == 0 or len(p_clean) % n != 0:
                raise ValueError(f"Les textes clair et chiffré doivent être non vides, de même longueur, et multiples de n={n}.")

            p_blocks = [[ord(ch) - 65 for ch in p_clean[i : i + n]] for i in range(0, len(p_clean), n)]
            c_blocks = [[ord(ch) - 65 for ch in c_clean[i : i + n]] for i in range(0, len(c_clean), n)]
            pairs = list(zip(p_blocks, c_blocks))

            res = known_plaintext_attack(n, pairs, strategy=self.var_strategy.get())
            self.last_attack_result = res

            self.txt_attack_log.delete("1.0", "end")
            lines = [
                f"STATUT DE L'ATTAQUE   : {res.status}",
                f"COMBINAISONS TESTÉES  : {res.combinations_tested}",
                f"EXPLICATION           : {res.explanation}",
                "-" * 78,
            ]
            if res.rejected_reasons:
                lines.append("SÉLECTIONS REJETÉES (détection gcd(det(P), 26) != 1) :")
                for r in res.rejected_reasons:
                    lines.append(f"  • {r}")
                lines.append("-" * 78)

            if res.P_matrix is not None:
                lines.append(f"MATRICE P RETENUE (blocs colonnes {res.selected_indices}) :")
                lines.append(format_matrix_str(res.P_matrix))
                lines.append(f"  -> det(P) = {res.det_P} | gcd(det(P), 26) = {res.gcd_det_26}")
                lines.append("\nMATRICE CHIFFRÉE C CORRESPONDANTE :")
                lines.append(format_matrix_str(res.C_matrix))
                lines.append("-" * 78)

            if res.recovered_key is not None:
                lines.append("CLÉ SECRÈTE K RETROUVÉE ET VALIDÉE PAR RECHIFFREMENT :")
                lines.append(format_matrix_str(res.recovered_key))
                if self.current_key is not None and len(self.current_key) == n:
                    match = res.recovered_key == self.current_key
                    lines.append(f"\nCOMPARAISON AVEC LA CLÉ DE L'ONGLET 1 : {'IDENTIQUE (100%)' if match else 'DIFFÉRENTE'}")

            self.txt_attack_log.insert("1.0", "\n".join(lines))
        except Exception as e:
            messagebox.showerror("Erreur lors de l'attaque", str(e))

    def _on_export_attack(self):
        if self.last_attack_result is None:
            messagebox.showwarning("Aucun résultat", "Exécutez d'abord une attaque avant d'exporter.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")], initialfile="attack_result.json")
        if not path:
            return
        res = self.last_attack_result
        with open(path, "w", encoding="utf-8") as f:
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
        messagebox.showinfo("Export réussi", f"Résultat enregistré dans :\n{path}")

    # -------------------------------------------------------------------------
    # TAB 3: EXPERIMENTS & FIGURES VIEWER
    # -------------------------------------------------------------------------
    def _build_tab_experiments(self):
        top = ttk.LabelFrame(self.tab_exp, text="Campagne Expérimentale Reproductible & Visualisation", style="Section.TLabelframe", padding=10)
        top.pack(fill="x", pady=(0, 8))

        ctrl = ttk.Frame(top)
        ctrl.pack(fill="x")

        ttk.Label(ctrl, text="Graine :").pack(side="left")
        self.var_exp_seed = tk.IntVar(value=42)
        ttk.Entry(ctrl, textvariable=self.var_exp_seed, width=8).pack(side="left", padx=(5, 12))

        ttk.Label(ctrl, text="Répétitions :").pack(side="left")
        self.var_exp_trials = tk.IntVar(value=100)
        ttk.Entry(ctrl, textvariable=self.var_exp_trials, width=8).pack(side="left", padx=(5, 15))

        self.btn_run_exp = ttk.Button(ctrl, text="Exécuter les expériences + Régénérer graphiques", style="Accent.TButton", command=self._on_run_experiments)
        self.btn_run_exp.pack(side="left")

        self.lbl_exp_status = ttk.Label(top, text="Prêt. Sélectionnez un graphique ci-dessous pour l'afficher.", foreground="#2B6CB0")
        self.lbl_exp_status.pack(anchor="w", pady=(6, 0))

        # Figure selector
        fig_bar = ttk.Frame(self.tab_exp)
        fig_bar.pack(fill="x", pady=4)
        ttk.Label(fig_bar, text="Graphique à afficher :").pack(side="left")
        self.var_fig_choice = tk.StringVar(value="probability_vs_n.png")
        figs = [
            "probability_vs_n.png",
            "pairs_needed.png",
            "pairs_needed_distribution.png",
            "performance_vs_n.png",
            "dependency_classification.png",
        ]
        cb_fig = ttk.Combobox(fig_bar, textvariable=self.var_fig_choice, values=figs, width=32, state="readonly")
        cb_fig.pack(side="left", padx=8)
        cb_fig.bind("<<ComboboxSelected>>", lambda _e: self._load_figure())
        ttk.Button(fig_bar, text="Rafraîchir l'image", command=self._load_figure).pack(side="left")

        self.canvas_frame = ttk.LabelFrame(self.tab_exp, text="Aperçu du Graphique Expérimental", style="Section.TLabelframe", padding=8)
        self.canvas_frame.pack(fill="both", expand=True)
        self.lbl_image = ttk.Label(self.canvas_frame, text="Chargement...", anchor="center")
        self.lbl_image.pack(fill="both", expand=True)

        self._photo_ref = None
        self._load_figure()

    def _load_figure(self):
        fig_path = Path("results/figures") / self.var_fig_choice.get()
        if not fig_path.exists():
            self.lbl_image.config(image="", text=f"Image introuvable : {fig_path}\nCliquez sur 'Exécuter les expériences' pour la générer.")
            return
        try:
            img = tk.PhotoImage(file=str(fig_path))
            # Subsample slightly if wider than 900px so it fits cleanly
            if img.width() > 920:
                factor = max(1, img.width() // 880)
                img = img.subsample(factor, factor)
            self._photo_ref = img
            self.lbl_image.config(image=img, text="")
        except Exception as e:
            self.lbl_image.config(image="", text=f"Erreur d'affichage : {e}")

    def _on_run_experiments(self):
        self.btn_run_exp.config(state="disabled")
        self.lbl_exp_status.config(text="Exécution des simulations en cours, veuillez patienter...")

        def worker():
            try:
                seed = int(self.var_exp_seed.get())
                trials = int(self.var_exp_trials.get())
                out = Path("results/csv")
                run_probability_experiment(trials=trials * 10, seed=seed, out_dir=out)
                run_pairs_needed_experiment(trials=trials, seed=seed, out_dir=out)
                run_performance_experiment(trials=trials, seed=seed, out_dir=out)
                run_dependency_experiment(seed=seed, out_dir=out)
                subprocess.run([sys.executable, "experiments/make_figures.py"], check=True)
                self.after(0, lambda: self._on_exp_done(True, "Expériences et graphiques mis à jour avec succès !"))
            except Exception as exc:
                self.after(0, lambda: self._on_exp_done(False, f"Erreur : {exc}"))

        threading.Thread(target=worker, daemon=True).start()

    def _on_exp_done(self, ok: bool, msg: str):
        self.btn_run_exp.config(state="normal")
        self.lbl_exp_status.config(text=msg, foreground="#2F855A" if ok else "#C53030")
        if ok:
            self._load_figure()


def launch_gui():
    app = HillCipherGUI()
    app.mainloop()


if __name__ == "__main__":
    launch_gui()