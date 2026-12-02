"""Modern Graphical User Interface (Tkinter) for Hill Cipher & Known-Plaintext Cryptanalysis."""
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

# Design System Palette
BG_APP = "#F1F5F9"        # Soft slate background
BG_SIDEBAR = "#0F172A"    # Deep navy sidebar
BG_CARD = "#FFFFFF"       # Pure white cards
BG_SUBTLE = "#F8FAFC"     # Light input/card tint
BORDER_COLOR = "#E2E8F0"  # Subtle card border

TEXT_PRIMARY = "#0F172A"
TEXT_MUTED = "#64748B"
TEXT_LIGHT = "#F8FAFC"

ACCENT = "#2563EB"        # Primary royal blue
ACCENT_HOVER = "#1D4ED8"
SUCCESS_BG = "#DCFCE7"
SUCCESS_FG = "#166534"
DANGER_BG = "#FEE2E2"
DANGER_FG = "#991B1B"
WARN_BG = "#FEF3C7"
WARN_FG = "#92400E"


def format_matrix_block(M) -> str:
    return "\n".join("  │ " + "  ".join(f"{v:2d}" for v in row) + " │" for row in M)


class HillCipherGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hill Cipher Cryptanalysis Studio — Z/26Z")
        self.geometry("1160x780")
        self.minsize(1000, 680)
        self.configure(bg=BG_APP)

        self.current_key = None
        self.last_attack_result = None
        self.matrix_entries = []
        self._photo_ref = None

        self._configure_styles()
        self._build_layout()
        self._select_page("cipher")

    def _configure_styles(self):
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure("App.TFrame", background=BG_APP)
        style.configure("Card.TFrame", background=BG_CARD)
        style.configure("Subtle.TFrame", background=BG_SUBTLE)

        style.configure("PageTitle.TLabel", background=BG_APP, foreground=TEXT_PRIMARY, font=("Segoe UI", 16, "bold"))
        style.configure("PageSub.TLabel", background=BG_APP, foreground=TEXT_MUTED, font=("Segoe UI", 10))
        style.configure("CardTitle.TLabel", background=BG_CARD, foreground=TEXT_PRIMARY, font=("Segoe UI", 11, "bold"))
        style.configure("CardBody.TLabel", background=BG_CARD, foreground=TEXT_MUTED, font=("Segoe UI", 9))
        style.configure("FieldLabel.TLabel", background=BG_CARD, foreground=TEXT_PRIMARY, font=("Segoe UI", 9, "bold"))

        style.configure(
            "Primary.TButton",
            background=ACCENT,
            foreground="white",
            font=("Segoe UI", 9, "bold"),
            padding=(14, 7),
            borderwidth=0,
        )
        style.map("Primary.TButton", background=[("active", ACCENT_HOVER)])

        style.configure(
            "Secondary.TButton",
            background="#E2E8F0",
            foreground=TEXT_PRIMARY,
            font=("Segoe UI", 9, "bold"),
            padding=(12, 7),
            borderwidth=0,
        )
        style.map("Secondary.TButton", background=[("active", "#CBD5E1")])

        style.configure(
            "Ghost.TButton",
            background=BG_SUBTLE,
            foreground=ACCENT,
            font=("Segoe UI", 9),
            padding=(10, 6),
            borderwidth=1,
        )

    @staticmethod
    def _set_readonly_text(widget: scrolledtext.ScrolledText, content: str):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", content)
        widget.configure(state="disabled")

    def _create_card(self, parent, title: str, subtitle: str = ""):
        outer = tk.Frame(parent, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1)
        inner = ttk.Frame(outer, style="Card.TFrame", padding=16)
        inner.pack(fill="both", expand=True)

        header = ttk.Frame(inner, style="Card.TFrame")
        header.pack(fill="x", pady=(0, 10))
        ttk.Label(header, text=title, style="CardTitle.TLabel").pack(anchor="w")
        if subtitle:
            ttk.Label(header, text=subtitle, style="CardBody.TLabel").pack(anchor="w", pady=(2, 0))

        return outer, inner

    # -------------------------------------------------------------------------
    # MAIN SHELL: SIDEBAR + CONTENT VIEWPORT
    # -------------------------------------------------------------------------
    def _build_layout(self):
        sidebar = tk.Frame(self, bg=BG_SIDEBAR, width=240)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        brand = tk.Frame(sidebar, bg=BG_SIDEBAR, padx=20, pady=24)
        brand.pack(fill="x")
        tk.Label(
            brand,
            text="HILL STUDIO",
            bg=BG_SIDEBAR,
            fg="#60A5FA",
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w")
        tk.Label(
            brand,
            text="Cryptanalyse\nà Clair Connu",
            bg=BG_SIDEBAR,
            fg=TEXT_LIGHT,
            justify="left",
            font=("Segoe UI", 15, "bold"),
        ).pack(anchor="w", pady=(4, 0))

        tk.Frame(sidebar, bg="#1E293B", height=1).pack(fill="x", padx=16, pady=(0, 16))

        self.nav_buttons = {}
        nav_items = [
            ("cipher", "  01   Clés & Chiffrement"),
            ("attack", "  02   Attaque KPA"),
            ("experiments", "  03   Expérimentations"),
        ]
        for key, label in nav_items:
            btn = tk.Button(
                sidebar,
                text=label,
                anchor="w",
                bg=BG_SIDEBAR,
                fg="#CBD5E1",
                activebackground="#1E293B",
                activeforeground="white",
                relief="flat",
                bd=0,
                padx=20,
                pady=12,
                font=("Segoe UI", 10, "bold"),
                cursor="hand2",
                command=lambda k=key: self._select_page(k),
            )
            btn.pack(fill="x", padx=10, pady=3)
            self.nav_buttons[key] = btn

        footer = tk.Frame(sidebar, bg=BG_SIDEBAR, padx=20, pady=20)
        footer.pack(side="bottom", fill="x")
        tk.Label(
            footer,
            text="Anneau : Z/26Z (A=0..Z=25)\nÉquation : C = K × P mod 26\nCritère : gcd(det(P), 26) = 1\nDimensions : n ∈ {2..6}",
            bg="#1E293B",
            fg="#94A3B8",
            justify="left",
            padx=12,
            pady=10,
            font=("Consolas", 8),
        ).pack(fill="x")

        self.viewport = ttk.Frame(self, style="App.TFrame", padding=22)
        self.viewport.pack(side="left", fill="both", expand=True)

        self.pages = {}
        self._build_page_cipher()
        self._build_page_attack()
        self._build_page_experiments()

    def _select_page(self, page_key: str):
        for frame in self.pages.values():
            frame.pack_forget()
        for k, btn in self.nav_buttons.items():
            if k == page_key:
                btn.configure(bg="#2563EB", fg="white")
            else:
                btn.configure(bg=BG_SIDEBAR, fg="#CBD5E1")
        self.pages[page_key].pack(fill="both", expand=True)
        if page_key == "experiments":
            self.after(30, self._load_figure)

    # -------------------------------------------------------------------------
    # PAGE 1: KEY MANAGEMENT & CIPHER
    # -------------------------------------------------------------------------
    def _build_page_cipher(self):
        page = ttk.Frame(self.viewport, style="App.TFrame")
        self.pages["cipher"] = page

        head = ttk.Frame(page, style="App.TFrame")
        head.pack(fill="x", pady=(0, 14))
        ttk.Label(head, text="Clés & Chiffrement Hill", style="PageTitle.TLabel").pack(anchor="w")
        ttk.Label(
            head,
            text="Générez une matrice inversible dans GL_n(Z/26Z), vérifiez ses invariants et chiffrez un message.",
            style="PageSub.TLabel",
        ).pack(anchor="w")

        top_row = ttk.Frame(page, style="App.TFrame")
        top_row.pack(fill="x", pady=(0, 14))
        top_row.columnconfigure(0, weight=3)
        top_row.columnconfigure(1, weight=2)

        # Card 1: Matrix Generator & Grid
        card_k_outer, card_k = self._create_card(
            top_row,
            "Matrice Secrète K (n × n)",
            "Modifiez les cellules directement ou générez une clé aléatoire reproductible.",
        )
        card_k_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        toolbar = ttk.Frame(card_k, style="Card.TFrame")
        toolbar.pack(fill="x", pady=(0, 12))

        ttk.Label(toolbar, text="Dimension n :", style="FieldLabel.TLabel").pack(side="left")
        self.var_n_cipher = tk.IntVar(value=3)
        cb_n = ttk.Combobox(toolbar, textvariable=self.var_n_cipher, values=[2, 3, 4, 5, 6], width=4, state="readonly")
        cb_n.pack(side="left", padx=(6, 14))
        cb_n.bind("<<ComboboxSelected>>", lambda _e: self._on_generate_key())

        ttk.Label(toolbar, text="Graine :", style="FieldLabel.TLabel").pack(side="left")
        self.var_seed_cipher = tk.StringVar(value="42")
        ttk.Entry(toolbar, textvariable=self.var_seed_cipher, width=8).pack(side="left", padx=(6, 14))

        ttk.Button(toolbar, text="Générer clé", style="Primary.TButton", command=self._on_generate_key).pack(side="left", padx=(0, 6))
        ttk.Button(toolbar, text="Vérifier saisie", style="Secondary.TButton", command=self._on_validate_manual_key).pack(side="left")

        self.matrix_grid_wrap = tk.Frame(card_k, bg=BG_SUBTLE, highlightbackground=BORDER_COLOR, highlightthickness=1, padx=14, pady=12)
        self.matrix_grid_wrap.pack(fill="x")
        self.matrix_grid_frame = tk.Frame(self.matrix_grid_wrap, bg=BG_SUBTLE)
        self.matrix_grid_frame.pack(anchor="center")

        # Card 2: Algebraic Properties
        card_info_outer, card_info = self._create_card(
            top_row,
            "Invariants Algébriques",
            "Condition nécessaire et suffisante : gcd(det(K), 26) = 1",
        )
        card_info_outer.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        self.badge_key_status = tk.Label(
            card_info,
            text="EN ATTENTE",
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=4,
            bg="#E2E8F0",
            fg=TEXT_PRIMARY,
        )
        self.badge_key_status.pack(anchor="w", pady=(0, 10))

        self.lbl_key_metrics = tk.Label(
            card_info,
            text="",
            justify="left",
            anchor="nw",
            bg=BG_SUBTLE,
            fg=TEXT_PRIMARY,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=12,
            pady=10,
            font=("Consolas", 10),
        )
        self.lbl_key_metrics.pack(fill="both", expand=True)

        # Card 3: Encryption / Decryption Workspace
        card_ed_outer, card_ed = self._create_card(
            page,
            "Chiffrement & Déchiffrement par Blocs Colonnes",
            "Les caractères non alphabétiques sont ignorés et les blocs incomplets complétés par 'X'.",
        )
        card_ed_outer.pack(fill="both", expand=True)

        ed_cols = ttk.Frame(card_ed, style="Card.TFrame")
        ed_cols.pack(fill="both", expand=True)
        ed_cols.columnconfigure(0, weight=1)
        ed_cols.columnconfigure(1, weight=1)

        left_ed = ttk.Frame(ed_cols, style="Card.TFrame")
        left_ed.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        ttk.Label(left_ed, text="Texte d'entrée (Clair ou Chiffré) :", style="FieldLabel.TLabel").pack(anchor="w", pady=(0, 4))
        self.txt_plain = scrolledtext.ScrolledText(
            left_ed, height=5, font=("Consolas", 11), relief="solid", bd=1, highlightthickness=0
        )
        self.txt_plain.insert("1.0", "ATTACKATDAWNWITHFULLMATHEMATICALRIGOR")
        self.txt_plain.pack(fill="both", expand=True)

        right_ed = ttk.Frame(ed_cols, style="Card.TFrame")
        right_ed.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        ttk.Label(right_ed, text="Sortie calculée (lecture seule) :", style="FieldLabel.TLabel").pack(anchor="w", pady=(0, 4))
        self.txt_cipher_out = scrolledtext.ScrolledText(
            right_ed, height=5, font=("Consolas", 11), bg=BG_SUBTLE, relief="solid", bd=1, highlightthickness=0, state="disabled"
        )
        self.txt_cipher_out.pack(fill="both", expand=True)

        action_bar = ttk.Frame(card_ed, style="Card.TFrame")
        action_bar.pack(fill="x", pady=(12, 0))
        ttk.Button(action_bar, text="Chiffrer (C = K × P mod 26)", style="Primary.TButton", command=self._on_encrypt).pack(side="left", padx=(0, 8))
        ttk.Button(action_bar, text="Déchiffrer (P = K⁻¹ × C mod 26)", style="Secondary.TButton", command=self._on_decrypt).pack(side="left", padx=(0, 8))
        ttk.Button(action_bar, text="⇄ Basculer sortie → entrée", style="Ghost.TButton", command=self._on_swap_io).pack(side="left")
        ttk.Button(
            action_bar,
            text="Envoyer vers l'Attaque KPA  →",
            style="Primary.TButton",
            command=self._on_transfer_to_attack,
        ).pack(side="right")

        self._on_generate_key()

    def _render_matrix_grid(self, K):
        for widget in self.matrix_grid_frame.winfo_children():
            widget.destroy()
        self.matrix_entries = []
        n = len(K)
        for r in range(n):
            row_entries = []
            for c in range(n):
                e = tk.Entry(
                    self.matrix_grid_frame,
                    width=4,
                    justify="center",
                    font=("Consolas", 12, "bold"),
                    bg="white",
                    fg=TEXT_PRIMARY,
                    relief="solid",
                    bd=1,
                )
                e.insert(0, str(K[r][c]))
                e.bind("<FocusOut>", lambda _e: self._sync_manual_key_silent())
                e.bind("<Return>", lambda _e: self._on_validate_manual_key())
                e.grid(row=r, column=c, padx=4, pady=4, ipady=4)
                row_entries.append(e)
            self.matrix_entries.append(row_entries)

    def _read_matrix_grid(self):
        n = int(self.var_n_cipher.get())
        K = []
        for r in range(n):
            row = []
            for c in range(n):
                val_str = self.matrix_entries[r][c].get().strip()
                row.append(int(val_str) % 26)
            K.append(row)
        return K

    def _sync_manual_key_silent(self):
        try:
            K = self._read_matrix_grid()
            self.current_key = K
            self._update_key_diagnostics(K)
        except Exception:
            self.badge_key_status.configure(text="⚠ SAISIE INCOMPLÈTE", bg=WARN_BG, fg=WARN_FG)

    def _update_key_diagnostics(self, K):
        det = determinant(K)
        g = gcd(det % 26, 26)
        inv = g == 1
        if inv:
            self.badge_key_status.configure(text="✓ CLÉ VALIDE DANS GL_n(Z/26Z)", bg=SUCCESS_BG, fg=SUCCESS_FG)
        else:
            self.badge_key_status.configure(text="✕ MATRICE NON INVERSIBLE MOD 26", bg=DANGER_BG, fg=DANGER_FG)

        self.lbl_key_metrics.configure(
            text=(
                f"Dimension        : {len(K)} × {len(K)}\n"
                f"det(K) dans Z    : {det}\n"
                f"det(K) mod 26    : {det % 26}\n"
                f"gcd(det(K), 26)  : {g}\n"
                f"Inversible mod 2 : {'Oui (impair)' if det % 2 != 0 else 'Non (pair)'}\n"
                f"Inversible mod 13: {'Oui' if det % 13 != 0 else 'Non (multiple de 13)'}"
            )
        )

    def _on_generate_key(self):
        try:
            n = int(self.var_n_cipher.get())
            seed_txt = self.var_seed_cipher.get().strip()
            seed = int(seed_txt) if seed_txt else None
            K = generate_valid_key(n, seed=seed)
            self.current_key = K
            self._render_matrix_grid(K)
            self._update_key_diagnostics(K)
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def _on_validate_manual_key(self):
        try:
            K = self._read_matrix_grid()
            self.current_key = K
            self._render_matrix_grid(K)
            self._update_key_diagnostics(K)
        except Exception as e:
            messagebox.showerror("Saisie invalide", f"Vérifiez que toutes les cases contiennent des entiers.\n({e})")

    def _on_encrypt(self):
        try:
            K = self._read_matrix_grid()
            self.current_key = K
            self._update_key_diagnostics(K)
            if not is_invertible_mod(K, 26):
                raise ValueError("La matrice K n'est pas inversible modulo 26.")
            pt = self.txt_plain.get("1.0", "end").strip()
            if not normalize_text(pt):
                raise ValueError("Saisissez au moins une lettre alphabétique dans le texte d'entrée.")
            ct = encrypt(pt, K)
            self._set_readonly_text(self.txt_cipher_out, ct)
        except Exception as e:
            messagebox.showerror("Chiffrement impossible", str(e))

    def _on_decrypt(self):
        try:
            K = self._read_matrix_grid()
            self.current_key = K
            self._update_key_diagnostics(K)
            if not is_invertible_mod(K, 26):
                raise ValueError("La matrice K n'est pas inversible modulo 26.")
            ct = self.txt_plain.get("1.0", "end").strip()
            if not normalize_text(ct):
                raise ValueError("Saisissez au moins une lettre alphabétique dans le texte d'entrée.")
            pt = decrypt(ct, K)
            self._set_readonly_text(self.txt_cipher_out, pt)
        except Exception as e:
            messagebox.showerror("Déchiffrement impossible", str(e))

    def _on_swap_io(self):
        out_txt = self.txt_cipher_out.get("1.0", "end").strip()
        if not out_txt:
            return
        self.txt_plain.delete("1.0", "end")
        self.txt_plain.insert("1.0", out_txt)
        self._set_readonly_text(self.txt_cipher_out, "")

    def _on_transfer_to_attack(self):
        try:
            K = self._read_matrix_grid()
            self.current_key = K
            self._update_key_diagnostics(K)
            if not is_invertible_mod(K, 26):
                raise ValueError("La matrice K doit être inversible modulo 26.")

            pt_raw = normalize_text(self.txt_plain.get("1.0", "end"))
            if not pt_raw:
                raise ValueError("Saisissez un texte clair avant le transfert.")

            ct_raw = encrypt(pt_raw, K)
            self._set_readonly_text(self.txt_cipher_out, ct_raw)

            n = len(K)
            rem = len(pt_raw) % n
            if rem != 0:
                pt_raw += "X" * (n - rem)

            self.var_n_attack.set(n)
            self.txt_att_plain.delete("1.0", "end")
            self.txt_att_plain.insert("1.0", pt_raw)
            self.txt_att_cipher.delete("1.0", "end")
            self.txt_att_cipher.insert("1.0", ct_raw)
            self._select_page("attack")
            self._on_run_attack()
        except Exception as e:
            messagebox.showerror("Transfert impossible", str(e))

    # -------------------------------------------------------------------------
    # PAGE 2: KNOWN-PLAINTEXT ATTACK (KPA)
    # -------------------------------------------------------------------------
    def _build_page_attack(self):
        page = ttk.Frame(self.viewport, style="App.TFrame")
        self.pages["attack"] = page

        head = ttk.Frame(page, style="App.TFrame")
        head.pack(fill="x", pady=(0, 14))
        ttk.Label(head, text="Attaque à Clair Connu (Known-Plaintext Attack)", style="PageTitle.TLabel").pack(anchor="w")
        ttk.Label(
            head,
            text="Reconstruction de K = C × P⁻¹ (mod 26) par sélection automatique de n blocs colonnes inversibles.",
            style="PageSub.TLabel",
        ).pack(anchor="w")

        card_in_outer, card_in = self._create_card(
            page,
            "Couples Clair / Chiffré Interceptés",
            "Utilisez les scénarios préconfigurés ci-dessous pour illustrer chaque cas mathématique lors de la soutenance.",
        )
        card_in_outer.pack(fill="x", pady=(0, 14))

        preset_bar = ttk.Frame(card_in, style="Card.TFrame")
        preset_bar.pack(fill="x", pady=(0, 10))

        ttk.Label(preset_bar, text="Scénarios démo :", style="FieldLabel.TLabel").pack(side="left", padx=(0, 8))
        ttk.Button(preset_bar, text="1. Nominal (n=3)", style="Ghost.TButton", command=self._load_demo_nominal).pack(side="left", padx=3)
        ttk.Button(preset_bar, text="2. Rejet singulier mod 2 (n=2)", style="Ghost.TButton", command=self._load_demo_singular).pack(side="left", padx=3)
        ttk.Button(preset_bar, text="3. Ambiguïté de rang (n=2)", style="Ghost.TButton", command=self._load_demo_ambiguous).pack(side="left", padx=3)

        right_cfg = ttk.Frame(preset_bar, style="Card.TFrame")
        right_cfg.pack(side="right")
        ttk.Label(right_cfg, text="n :", style="FieldLabel.TLabel").pack(side="left")
        self.var_n_attack = tk.IntVar(value=3)
        ttk.Combobox(right_cfg, textvariable=self.var_n_attack, values=[2, 3, 4, 5, 6], width=3, state="readonly").pack(side="left", padx=(4, 10))
        ttk.Label(right_cfg, text="Stratégie :", style="FieldLabel.TLabel").pack(side="left")
        self.var_strategy = tk.StringVar(value="exhaustive")
        ttk.Combobox(right_cfg, textvariable=self.var_strategy, values=["exhaustive", "random"], width=11, state="readonly").pack(side="left", padx=(4, 0))

        io_grid = ttk.Frame(card_in, style="Card.TFrame")
        io_grid.pack(fill="x")
        io_grid.columnconfigure(0, weight=1)
        io_grid.columnconfigure(1, weight=1)

        f_p = ttk.Frame(io_grid, style="Card.TFrame")
        f_p.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        ttk.Label(f_p, text="Texte clair connu (P) :", style="FieldLabel.TLabel").pack(anchor="w", pady=(0, 4))
        self.txt_att_plain = tk.Text(f_p, height=2, font=("Consolas", 11), relief="solid", bd=1)
        self.txt_att_plain.pack(fill="x")

        f_c = ttk.Frame(io_grid, style="Card.TFrame")
        f_c.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        ttk.Label(f_c, text="Texte chiffré intercepté (C) :", style="FieldLabel.TLabel").pack(anchor="w", pady=(0, 4))
        self.txt_att_cipher = tk.Text(f_c, height=2, font=("Consolas", 11), relief="solid", bd=1)
        self.txt_att_cipher.pack(fill="x")

        btn_row = ttk.Frame(card_in, style="Card.TFrame")
        btn_row.pack(fill="x", pady=(12, 0))
        ttk.Button(btn_row, text="Lancer l'attaque à clair connu", style="Primary.TButton", command=self._on_run_attack).pack(side="left")
        ttk.Button(btn_row, text="Exporter le diagnostic (JSON)", style="Secondary.TButton", command=self._on_export_attack).pack(side="right")

        card_res_outer, card_res = self._create_card(
            page,
            "Résultat de la Cryptanalyse & Journal de Sélection",
        )
        card_res_outer.pack(fill="both", expand=True)

        status_strip = ttk.Frame(card_res, style="Card.TFrame")
        status_strip.pack(fill="x", pady=(0, 8))
        self.badge_attack_status = tk.Label(
            status_strip, text="PRÊT", font=("Segoe UI", 9, "bold"), padx=10, pady=4, bg="#E2E8F0", fg=TEXT_PRIMARY
        )
        self.badge_attack_status.pack(side="left")
        self.lbl_attack_summary = ttk.Label(status_strip, text="", style="CardBody.TLabel")
        self.lbl_attack_summary.pack(side="left", padx=12)

        self.txt_attack_log = scrolledtext.ScrolledText(
            card_res, font=("Consolas", 10), bg=BG_SUBTLE, relief="solid", bd=1, highlightthickness=0, state="disabled"
        )
        self.txt_attack_log.pack(fill="both", expand=True)

        self._load_demo_nominal()
        self._on_run_attack()

    def _load_demo_nominal(self):
        self.var_n_attack.set(3)
        self.txt_att_plain.delete("1.0", "end")
        self.txt_att_plain.insert("1.0", "ATTACKATDAWN")
        self.txt_att_cipher.delete("1.0", "end")
        self.txt_att_cipher.insert("1.0", "FKMFGULNCDPK")
        self._on_run_attack()

    def _load_demo_singular(self):
        self.var_n_attack.set(2)
        K = [[5, 8], [17, 3]]
        pt = "AACABAAB"
        ct = encrypt(pt, K)
        self.txt_att_plain.delete("1.0", "end")
        self.txt_att_plain.insert("1.0", pt)
        self.txt_att_cipher.delete("1.0", "end")
        self.txt_att_cipher.insert("1.0", ct)
        self._on_run_attack()

    def _load_demo_ambiguous(self):
        self.var_n_attack.set(2)
        K = [[5, 8], [17, 3]]
        pt = "CAEACAEA"
        ct = encrypt(pt, K)
        self.txt_att_plain.delete("1.0", "end")
        self.txt_att_plain.insert("1.0", pt)
        self.txt_att_cipher.delete("1.0", "end")
        self.txt_att_cipher.insert("1.0", ct)
        self._on_run_attack()

    def _on_run_attack(self):
        try:
            n = int(self.var_n_attack.get())
            p_clean = normalize_text(self.txt_att_plain.get("1.0", "end"))
            c_clean = normalize_text(self.txt_att_cipher.get("1.0", "end"))
            if len(p_clean) != len(c_clean) or len(p_clean) == 0 or len(p_clean) % n != 0:
                raise ValueError(f"Les textes doivent être non vides, de même longueur et multiples de n={n}.")

            p_blocks = [[ord(ch) - 65 for ch in p_clean[i : i + n]] for i in range(0, len(p_clean), n)]
            c_blocks = [[ord(ch) - 65 for ch in c_clean[i : i + n]] for i in range(0, len(c_clean), n)]
            pairs = list(zip(p_blocks, c_blocks))

            res = known_plaintext_attack(n, pairs, strategy=self.var_strategy.get())
            self.last_attack_result = res

            if res.status == "KEY_RECOVERED":
                self.badge_attack_status.configure(text="✓ CLÉ RETROUVÉE & VALIDÉE", bg=SUCCESS_BG, fg=SUCCESS_FG)
            elif res.status == "AMBIGUOUS_KEY":
                self.badge_attack_status.configure(text="⚠ AMBIGUÏTÉ DE RANG", bg=WARN_BG, fg=WARN_FG)
            else:
                self.badge_attack_status.configure(text=f"✕ {res.status}", bg=DANGER_BG, fg=DANGER_FG)

            self.lbl_attack_summary.configure(text=f"Combinaisons testées : {res.combinations_tested}")

            lines = [f"Diagnostic : {res.explanation}", ""]
            if res.rejected_reasons:
                lines.append("Sélections rejetées (condition gcd(det(P), 26) = 1 non satisfaite) :")
                for r in res.rejected_reasons:
                    lines.append(f"  • {r}")
                lines.append("")

            if res.P_matrix is not None:
                lines.append(f"Matrice P retenue (blocs colonnes {res.selected_indices}) — det(P) = {res.det_P}, gcd(det(P), 26) = {res.gcd_det_26} :")
                lines.append(format_matrix_block(res.P_matrix))
                lines.append("")

            if res.recovered_key is not None:
                lines.append("Matrice secrète K retrouvée (vérifiée par rechiffrement sur tous les blocs) :")
                lines.append(format_matrix_block(res.recovered_key))
                if self.current_key is not None and len(self.current_key) == n:
                    match = res.recovered_key == self.current_key
                    lines.append(f"\nComparaison avec la clé de l'onglet 1 : {'IDENTIQUE (100 %)' if match else 'DIFFÉRENTE'}")

            self._set_readonly_text(self.txt_attack_log, "\n".join(lines))
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def _on_export_attack(self):
        if self.last_attack_result is None:
            messagebox.showwarning("Aucun résultat", "Lancez d'abord une attaque.")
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
        messagebox.showinfo("Export réussi", f"Fichier enregistré :\n{path}")

    # -------------------------------------------------------------------------
    # PAGE 3: EXPERIMENTS & CHARTS
    # -------------------------------------------------------------------------
    def _build_page_experiments(self):
        page = ttk.Frame(self.viewport, style="App.TFrame")
        self.pages["experiments"] = page

        head = ttk.Frame(page, style="App.TFrame")
        head.pack(fill="x", pady=(0, 14))
        ttk.Label(head, text="Campagne Expérimentale & Visualisation", style="PageTitle.TLabel").pack(anchor="w")
        ttk.Label(
            head,
            text="Exécutez les simulations reproductibles (CSV + métadonnées) et inspectez les courbes de résultats.",
            style="PageSub.TLabel",
        ).pack(anchor="w")

        card_ctrl_outer, card_ctrl = self._create_card(page, "Paramètres de Simulation & Sélection de Graphique")
        card_ctrl_outer.pack(fill="x", pady=(0, 14))

        bar = ttk.Frame(card_ctrl, style="Card.TFrame")
        bar.pack(fill="x")

        ttk.Label(bar, text="Graine :", style="FieldLabel.TLabel").pack(side="left")
        self.var_exp_seed = tk.StringVar(value="42")
        ttk.Entry(bar, textvariable=self.var_exp_seed, width=7).pack(side="left", padx=(5, 12))

        ttk.Label(bar, text="Répétitions :", style="FieldLabel.TLabel").pack(side="left")
        self.var_exp_trials = tk.StringVar(value="100")
        ttk.Entry(bar, textvariable=self.var_exp_trials, width=7).pack(side="left", padx=(5, 14))

        self.btn_run_exp = ttk.Button(bar, text="Relancer les expériences", style="Primary.TButton", command=self._on_run_experiments)
        self.btn_run_exp.pack(side="left", padx=(0, 18))

        ttk.Label(bar, text="Courbe :", style="FieldLabel.TLabel").pack(side="left")
        self.var_fig_choice = tk.StringVar(value="probability_vs_n.png")
        figs = [
            "probability_vs_n.png",
            "pairs_needed.png",
            "pairs_needed_distribution.png",
            "performance_vs_n.png",
            "dependency_classification.png",
        ]
        cb = ttk.Combobox(bar, textvariable=self.var_fig_choice, values=figs, width=28, state="readonly")
        cb.pack(side="left", padx=(6, 0))
        cb.bind("<<ComboboxSelected>>", lambda _e: self._load_figure())

        self.lbl_exp_status = ttk.Label(card_ctrl, text="Prêt. Graphiques chargés depuis results/figures/.", style="CardBody.TLabel")
        self.lbl_exp_status.pack(anchor="w", pady=(8, 0))

        card_fig_outer, card_fig = self._create_card(page, "Visualisation Graphique")
        card_fig_outer.pack(fill="both", expand=True)

        self.lbl_image = tk.Label(card_fig, bg=BG_SUBTLE, text="Chargement...", anchor="center")
        self.lbl_image.pack(fill="both", expand=True)

        self._load_figure()

    def _load_figure(self):
        fig_path = Path("results/figures") / self.var_fig_choice.get()
        if not fig_path.exists():
            self.lbl_image.configure(image="", text=f"Graphique introuvable : {fig_path}\nCliquez sur 'Relancer les expériences'.")
            return
        try:
            img = tk.PhotoImage(file=str(fig_path))
            self.update_idletasks()
            avail_w = max(620, self.lbl_image.winfo_width() - 24)
            avail_h = max(360, self.lbl_image.winfo_height() - 24)
            factor_w = (img.width() + avail_w - 1) // avail_w
            factor_h = (img.height() + avail_h - 1) // avail_h
            factor = max(1, factor_w, factor_h)
            if factor > 1:
                img = img.subsample(factor, factor)
            self._photo_ref = img
            self.lbl_image.configure(image=img, text="")
        except Exception as e:
            self.lbl_image.configure(image="", text=f"Erreur d'affichage : {e}")

    def _on_run_experiments(self):
        try:
            seed = int(self.var_exp_seed.get().strip())
            trials = int(self.var_exp_trials.get().strip())
            if trials <= 0:
                raise ValueError("Le nombre de répétitions doit être strictement positif.")
        except Exception as e:
            messagebox.showerror("Paramètres invalides", f"Vérifiez la graine et le nombre de répétitions.\n({e})")
            return

        self.btn_run_exp.configure(state="disabled")
        self.lbl_exp_status.configure(text="Exécution des expériences en cours...")

        def worker():
            try:
                out = Path("results/csv")
                run_probability_experiment(trials=trials * 10, seed=seed, out_dir=out)
                run_pairs_needed_experiment(trials=trials, seed=seed, out_dir=out)
                run_performance_experiment(trials=trials, seed=seed, out_dir=out)
                run_dependency_experiment(seed=seed, out_dir=out)
                subprocess.run([sys.executable, "experiments/make_figures.py"], check=True)
                self.after(0, lambda: self._on_exp_done(True, "Expériences terminées et graphiques actualisés."))
            except Exception as exc:
                self.after(0, lambda: self._on_exp_done(False, f"Erreur : {exc}"))

        threading.Thread(target=worker, daemon=True).start()

    def _on_exp_done(self, ok: bool, msg: str):
        self.btn_run_exp.configure(state="normal")
        self.lbl_exp_status.configure(text=msg)
        if ok:
            self._load_figure()


def launch_gui():
    app = HillCipherGUI()
    app.mainloop()


if __name__ == "__main__":
    launch_gui()