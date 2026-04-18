"""Tkinter GUI for the Aquarium Fertilizer Stock Solution Calculator."""

import tkinter as tk
from tkinter import ttk, messagebox

from salt_db import (
    get_available_nutrients,
    get_salt_options_for_nutrient,
    list_salts,
)
from calculator import calculate_stock_solutions, parse_salt_selection


# Default nutrient targets (matching user's 165L tank reference values)
DEFAULT_ROWS = [
    ("NO3", "6.00", "Magnesium Nitrate"),
    ("PO4", "1.50", "MKP"),
    ("K", "7.00", "Potassium Sulphate + Potassium Nitrate"),
    ("Mg", "1.95", "Epsom Salt"),
]


class FertCalcGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Aquarium Fertilizer Stock Solution Calculator")
        self.root.minsize(1050, 720)

        self.target_rows = []  # list of row widget dicts

        self._build_params_frame()
        self._build_targets_frame()
        self._build_buttons_frame()
        self._build_results_frame()

        # Populate default rows
        for nutrient, target, salt_sel in DEFAULT_ROWS:
            self._add_target_row(nutrient, target, salt_sel)

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_params_frame(self):
        frame = ttk.LabelFrame(self.root, text="Parameters", padding=10)
        frame.pack(fill=tk.X, padx=10, pady=(10, 5))

        ttk.Label(frame, text="Stock Volume (ml):").grid(row=0, column=0, sticky=tk.W)
        self.stock_vol_var = tk.StringVar(value="500")
        ttk.Entry(frame, textvariable=self.stock_vol_var, width=10).grid(
            row=0, column=1, padx=(5, 20)
        )

        ttk.Label(frame, text="Tank Volume (L):").grid(row=0, column=2, sticky=tk.W)
        self.tank_vol_var = tk.StringVar(value="165")
        ttk.Entry(frame, textvariable=self.tank_vol_var, width=10).grid(
            row=0, column=3, padx=(5, 20)
        )

        ttk.Label(frame, text="Dose Volume (ml):").grid(row=0, column=4, sticky=tk.W)
        self.dose_vol_var = tk.StringVar(value="5")
        ttk.Entry(frame, textvariable=self.dose_vol_var, width=10).grid(
            row=0, column=5, padx=(5, 20)
        )

        ttk.Label(frame, text="Solubility Buffer %:").grid(row=0, column=6, sticky=tk.W)
        self.sol_buffer_var = tk.StringVar(value="80")
        sol_entry = ttk.Entry(frame, textvariable=self.sol_buffer_var, width=6)
        sol_entry.grid(row=0, column=7, padx=(5, 0))
        ttk.Label(
            frame,
            text="(safe cap = buffer % of max. Accounts for\nmulti-salt ionic effects in shared bottle.)",
            font=("TkDefaultFont", 8),
            foreground="#555",
        ).grid(row=0, column=8, padx=(6, 0), sticky=tk.W)

    def _build_targets_frame(self):
        self.targets_frame = ttk.LabelFrame(
            self.root, text="Nutrient Targets", padding=10
        )
        self.targets_frame.pack(fill=tk.X, padx=10, pady=5)

        # Header
        header = ttk.Frame(self.targets_frame)
        header.pack(fill=tk.X)
        ttk.Label(header, text="Nutrient", width=10, anchor=tk.W).pack(
            side=tk.LEFT, padx=(0, 5)
        )
        ttk.Label(header, text="Target %", width=10, anchor=tk.W).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Label(header, text="Salt(s)", width=45, anchor=tk.W).pack(
            side=tk.LEFT, padx=5
        )

        # Container for dynamic rows
        self.rows_container = ttk.Frame(self.targets_frame)
        self.rows_container.pack(fill=tk.X, pady=(5, 0))

    def _build_buttons_frame(self):
        frame = ttk.Frame(self.root, padding=(10, 5))
        frame.pack(fill=tk.X)

        ttk.Button(frame, text="+ Add Nutrient", command=self._on_add_row).pack(
            side=tk.LEFT, padx=(0, 10)
        )
        ttk.Button(
            frame, text="Calculate", command=self._on_calculate, style="Accent.TButton"
        ).pack(side=tk.LEFT, padx=10)
        ttk.Button(frame, text="Clear Results", command=self._clear_results).pack(
            side=tk.LEFT, padx=10
        )

    def _build_results_frame(self):
        self.results_frame = ttk.LabelFrame(
            self.root, text="Results", padding=10
        )
        self.results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(5, 10))

        # Top half: two treeviews side by side
        tables_frame = ttk.Frame(self.results_frame)
        tables_frame.pack(fill=tk.BOTH, expand=True)

        # --- Recipe table (left) ---
        recipe_frame = ttk.LabelFrame(tables_frame, text="Recipe", padding=5)
        recipe_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        cols_r = ("stock", "salt", "grams", "salt_g_per_L", "nutrient_g_per_L", "solubility")
        self.recipe_tree = ttk.Treeview(
            recipe_frame, columns=cols_r, show="headings", height=6
        )
        self.recipe_tree.heading("stock", text="Stock")
        self.recipe_tree.heading("salt", text="Salt")
        self.recipe_tree.heading("grams", text="Grams")
        self.recipe_tree.heading("salt_g_per_L", text="Salt g/L")
        self.recipe_tree.heading("nutrient_g_per_L", text="Nutrient g/L")
        self.recipe_tree.heading("solubility", text="Sol. eff/max")
        self.recipe_tree.column("stock", width=55, anchor=tk.CENTER)
        self.recipe_tree.column("salt", width=155, anchor=tk.W)
        self.recipe_tree.column("grams", width=65, anchor=tk.E)
        self.recipe_tree.column("salt_g_per_L", width=70, anchor=tk.E)
        self.recipe_tree.column("nutrient_g_per_L", width=90, anchor=tk.E)
        self.recipe_tree.column("solubility", width=105, anchor=tk.CENTER)
        self.recipe_tree.pack(fill=tk.BOTH, expand=True)

        # --- Verification table (right) ---
        verif_frame = ttk.LabelFrame(tables_frame, text="Verification", padding=5)
        verif_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))

        cols_v = ("nutrient", "target", "achieved", "deviation", "status")
        self.verif_tree = ttk.Treeview(
            verif_frame, columns=cols_v, show="headings", height=6
        )
        self.verif_tree.heading("nutrient", text="Nutrient")
        self.verif_tree.heading("target", text="Target %")
        self.verif_tree.heading("achieved", text="Achieved %")
        self.verif_tree.heading("deviation", text="Deviation")
        self.verif_tree.heading("status", text="Status")
        self.verif_tree.column("nutrient", width=65, anchor=tk.CENTER)
        self.verif_tree.column("target", width=75, anchor=tk.E)
        self.verif_tree.column("achieved", width=85, anchor=tk.E)
        self.verif_tree.column("deviation", width=80, anchor=tk.E)
        self.verif_tree.column("status", width=50, anchor=tk.CENTER)
        self.verif_tree.pack(fill=tk.BOTH, expand=True)

        # --- Tank PPM row ---
        self.ppm_var = tk.StringVar(value="")
        ppm_frame = ttk.Frame(self.results_frame)
        ppm_frame.pack(fill=tk.X, pady=(8, 0))
        ttk.Label(ppm_frame, text="Tank PPM per dose:", font=("", 10, "bold")).pack(
            side=tk.LEFT
        )
        ttk.Label(ppm_frame, textvariable=self.ppm_var, font=("", 10)).pack(
            side=tk.LEFT, padx=5
        )

        # --- All nutrients summary ---
        self.all_nut_var = tk.StringVar(value="")
        all_nut_frame = ttk.Frame(self.results_frame)
        all_nut_frame.pack(fill=tk.X, pady=(2, 0))
        ttk.Label(
            all_nut_frame, text="All nutrients (g/L total):", font=("", 9)
        ).pack(side=tk.LEFT)
        ttk.Label(
            all_nut_frame, textvariable=self.all_nut_var, font=("", 9)
        ).pack(side=tk.LEFT, padx=5)

        # --- Warnings ---
        warn_frame = ttk.LabelFrame(self.results_frame, text="Warnings", padding=5)
        warn_frame.pack(fill=tk.X, pady=(8, 0))
        self.warnings_text = tk.Text(
            warn_frame, height=4, wrap=tk.WORD, state=tk.DISABLED,
            background="#fff8e1", font=("", 10)
        )
        self.warnings_text.pack(fill=tk.X)

    # ------------------------------------------------------------------
    # Target row management
    # ------------------------------------------------------------------

    def _add_target_row(self, nutrient="", target="", salt_sel=""):
        row_frame = ttk.Frame(self.rows_container)
        row_frame.pack(fill=tk.X, pady=2)

        available_nutrients = get_available_nutrients()

        nutrient_var = tk.StringVar(value=nutrient)
        nutrient_combo = ttk.Combobox(
            row_frame, textvariable=nutrient_var, values=available_nutrients,
            width=8, state="readonly"
        )
        nutrient_combo.pack(side=tk.LEFT, padx=(0, 5))

        target_var = tk.StringVar(value=target)
        target_entry = ttk.Entry(row_frame, textvariable=target_var, width=10)
        target_entry.pack(side=tk.LEFT, padx=5)

        salt_var = tk.StringVar(value=salt_sel)
        salt_combo = ttk.Combobox(
            row_frame, textvariable=salt_var, width=42, state="readonly"
        )
        salt_combo.pack(side=tk.LEFT, padx=5)

        # Populate salt options based on current nutrient
        if nutrient:
            salt_combo["values"] = get_salt_options_for_nutrient(nutrient)

        delete_btn = ttk.Button(
            row_frame, text="\u2715", width=3,
            command=lambda: self._delete_target_row(row_data)
        )
        delete_btn.pack(side=tk.LEFT, padx=5)

        row_data = {
            "frame": row_frame,
            "nutrient_var": nutrient_var,
            "nutrient_combo": nutrient_combo,
            "target_var": target_var,
            "target_entry": target_entry,
            "salt_var": salt_var,
            "salt_combo": salt_combo,
        }
        self.target_rows.append(row_data)

        # Update salt dropdown when nutrient changes
        nutrient_combo.bind(
            "<<ComboboxSelected>>",
            lambda e, r=row_data: self._on_nutrient_changed(r),
        )

    def _on_nutrient_changed(self, row_data):
        nutrient = row_data["nutrient_var"].get()
        options = get_salt_options_for_nutrient(nutrient)
        row_data["salt_combo"]["values"] = options
        if options:
            row_data["salt_var"].set(options[0])
        else:
            row_data["salt_var"].set("")

    def _delete_target_row(self, row_data):
        if len(self.target_rows) <= 1:
            return  # keep at least one row
        row_data["frame"].destroy()
        self.target_rows.remove(row_data)

    def _on_add_row(self):
        self._add_target_row()

    # ------------------------------------------------------------------
    # Calculation
    # ------------------------------------------------------------------

    def _on_calculate(self):
        # Validate parameters
        try:
            stock_vol = float(self.stock_vol_var.get())
            tank_vol = float(self.tank_vol_var.get())
            dose_vol = float(self.dose_vol_var.get())
            sol_buffer = float(self.sol_buffer_var.get()) / 100.0
            assert stock_vol > 0 and tank_vol > 0 and dose_vol > 0
            assert 0.1 <= sol_buffer <= 1.0
        except (ValueError, AssertionError):
            messagebox.showerror(
                "Invalid Input",
                "Stock volume, tank volume, and dose volume must be positive numbers.\n"
                "Solubility Buffer must be between 10 and 100.",
            )
            return

        # Collect targets and salt assignments
        targets = {}
        salt_assignments = {}
        for row in self.target_rows:
            nutrient = row["nutrient_var"].get().strip()
            target_str = row["target_var"].get().strip()
            salt_sel = row["salt_var"].get().strip()

            if not nutrient or not target_str or not salt_sel:
                messagebox.showerror(
                    "Incomplete Row",
                    "Each row must have a nutrient, target %, and salt selected.",
                )
                return

            try:
                target_val = float(target_str)
                assert target_val > 0
            except (ValueError, AssertionError):
                messagebox.showerror(
                    "Invalid Target",
                    f"Target for {nutrient} must be a positive number.",
                )
                return

            if nutrient in targets:
                messagebox.showerror(
                    "Duplicate Nutrient",
                    f"Nutrient '{nutrient}' is listed more than once. "
                    "Remove the duplicate.",
                )
                return

            targets[nutrient] = target_val
            salt_assignments[nutrient] = parse_salt_selection(salt_sel)

        if not targets:
            messagebox.showwarning("No Targets", "Add at least one nutrient target.")
            return

        # Run calculation
        try:
            result = calculate_stock_solutions(
                targets, salt_assignments, stock_vol, tank_vol, dose_vol,
                solubility_buffer=sol_buffer,
            )
        except Exception as exc:
            messagebox.showerror("Calculation Error", str(exc))
            return

        self._display_results(result)

    # ------------------------------------------------------------------
    # Display results
    # ------------------------------------------------------------------

    def _clear_results(self):
        for item in self.recipe_tree.get_children():
            self.recipe_tree.delete(item)
        for item in self.verif_tree.get_children():
            self.verif_tree.delete(item)
        self.ppm_var.set("")
        self.all_nut_var.set("")
        self.warnings_text.configure(state=tk.NORMAL)
        self.warnings_text.delete("1.0", tk.END)
        self.warnings_text.configure(state=tk.DISABLED)

    def _display_results(self, result):
        self._clear_results()

        # Recipe table
        for s in result["stocks"]:
            eff = s["effective_solubility_limit"]
            raw = s["solubility_limit"]
            if s["solubility_hit"]:
                sol_status = f"\u26a0 {eff:.0f}/{raw:.0f}"
            else:
                sol_status = f"\u2713 {eff:.0f}/{raw:.0f}"
            self.recipe_tree.insert("", tk.END, values=(
                s["nutrient"],
                f"{s['salt_name']} ({s['salt_formula']})",
                f"{s['grams']:.2f}",
                f"{s['g_per_L']:.2f}",
                f"{s['primary_nutrient_g_per_L']:.2f}",
                sol_status,
            ))

        # Verification table
        for v in result["verifications"]:
            status = "\u2713" if v["passed"] else "\u2717"
            self.verif_tree.insert("", tk.END, values=(
                v["nutrient"],
                f"{v['target_pct']:.2f}",
                f"{v['achieved_pct']:.2f}",
                f"{v['deviation_pct']:+.2f}%",
                status,
            ))

        # Tank PPM
        ppm_parts = [f"{n}: {v}" for n, v in result["tank_ppms"].items()]
        self.ppm_var.set("   ".join(ppm_parts))

        # All nutrients
        nut_parts = [f"{n}: {v:.2f}" for n, v in result["all_nutrients_g_per_L"].items()]
        self.all_nut_var.set("   ".join(nut_parts))

        # Warnings
        self.warnings_text.configure(state=tk.NORMAL)
        if result["warnings"]:
            self.warnings_text.insert(tk.END, "\n".join(result["warnings"]))
        else:
            self.warnings_text.insert(
                tk.END,
                f"\u2713 All targets met within \u00b15% tolerance. "
                f"Converged in {result['iterations']} iteration(s)."
            )
        self.warnings_text.configure(state=tk.DISABLED)
