"""Iterative fill algorithm for calculating stock solution recipes.

Given target nutrient concentrations (%) and salt assignments per stock bottle,
computes grams of each salt to dissolve, accounting for cross-contributions
between stocks (e.g., MKP in P-stock also delivers K, reducing K-stock need).
"""

from salt_db import get_salt


def parse_salt_selection(selection):
    """Parse a dropdown selection string into a list of salt names.

    "Potassium Sulphate + Potassium Nitrate" -> ["Potassium Sulphate", "Potassium Nitrate"]
    "MKP" -> ["MKP"]
    """
    if " + " in selection:
        return [s.strip() for s in selection.split(" + ")]
    return [selection]


def calculate_stock_solutions(targets, salt_assignments, stock_volume_ml,
                              tank_volume_L, dose_ml, solubility_buffer=0.80):
    """Calculate how much of each salt to add to each stock solution.

    Uses Jacobi-style fixed-point iteration: each iteration uses the PREVIOUS
    iteration's salt amounts to compute cross-stock side contributions, then
    recalculates each stock's salt needs.

    Args:
        targets: dict of nutrient -> target % in stock
                 e.g. {"NO3": 6.0, "PO4": 1.5, "K": 7.0, "Mg": 1.95}
        salt_assignments: dict of nutrient -> list of salt names (priority order)
                 e.g. {"NO3": ["Magnesium Nitrate"], "K": ["Potassium Sulphate", "Potassium Nitrate"]}
        stock_volume_ml: volume of each stock bottle in ml
        tank_volume_L: aquarium volume in liters
        dose_ml: dose volume in ml per stock bottle
        solubility_buffer: fraction of max solubility to use as safe cap (default 0.80 = 80%).
                           Accounts for reduced effective solubility when multiple salts share
                           the same solution (ionic strength / salting-out effect).

    Returns:
        dict with keys: stocks, verifications, tank_ppms, warnings,
                        all_nutrients_g_per_L, iterations
    """
    solubility_buffer = max(0.1, min(1.0, solubility_buffer))  # clamp 10%-100%
    stock_volume_L = stock_volume_ml / 1000.0
    dose_L = dose_ml / 1000.0

    # Convert target % to g/L  (6% = 6 g per 100ml = 60 g/L)
    target_g_per_L = {n: v * 10.0 for n, v in targets.items()}

    # Resolve salt objects
    salt_objects = {}
    for salt_names in salt_assignments.values():
        for name in salt_names:
            if name not in salt_objects:
                salt_objects[name] = get_salt(name)

    # Initialize amounts (g/L of each salt in its stock bottle)
    salt_amounts = {name: 0.0 for name in salt_objects}

    warnings = []
    solubility_hits = set()

    # --- Iterative fill ---
    max_iter = 30
    converged_at = max_iter
    for iteration in range(max_iter):
        prev_amounts = dict(salt_amounts)

        for nutrient, salt_names in salt_assignments.items():
            # Side contributions to this nutrient from OTHER stocks (prev iteration)
            side_from_others = 0.0
            for other_nut, other_names in salt_assignments.items():
                if other_nut == nutrient:
                    continue
                for sname in other_names:
                    salt = salt_objects[sname]
                    if nutrient in salt.nutrients:
                        side_from_others += prev_amounts[sname] * salt.nutrients[nutrient]

            # How much this stock still needs to deliver
            remaining = max(0.0, target_g_per_L[nutrient] - side_from_others)

            # Fill salts in priority order (first salt filled up to solubility,
            # then overflow to next salt)
            for sname in salt_names:
                salt = salt_objects[sname]
                if remaining <= 0.0:
                    salt_amounts[sname] = 0.0
                    continue

                frac = salt.nutrients[nutrient]
                required_g_per_L = remaining / frac

                # Cap at buffered solubility limit
                effective_limit = salt.solubility * solubility_buffer
                if required_g_per_L > effective_limit:
                    required_g_per_L = effective_limit
                    solubility_hits.add(sname)

                salt_amounts[sname] = required_g_per_L
                remaining -= required_g_per_L * frac

        # Convergence check
        max_delta = max(
            abs(salt_amounts[k] - prev_amounts[k]) for k in salt_amounts
        )
        if max_delta < 0.001:
            converged_at = iteration + 1
            break

    # --- Build stock results ---
    stocks = []
    for nutrient, salt_names in salt_assignments.items():
        for sname in salt_names:
            g_per_L = salt_amounts[sname]
            grams = g_per_L * stock_volume_L
            salt = salt_objects[sname]
            # Nutrient contributions from this salt (nutrient -> g/L)
            nutrient_contribs = {
                n: round(g_per_L * frac, 2)
                for n, frac in salt.nutrients.items()
            }
            # Primary nutrient g/L for this stock row
            primary_nutrient_g_per_L = round(
                g_per_L * salt.nutrients.get(nutrient, 0), 2
            )
            effective_limit = round(salt.solubility * solubility_buffer, 1)
            stocks.append({
                "nutrient": nutrient,
                "salt_name": sname,
                "salt_formula": salt.formula,
                "grams": round(grams, 2),
                "g_per_L": round(g_per_L, 2),
                "primary_nutrient_g_per_L": primary_nutrient_g_per_L,
                "nutrient_contributions": nutrient_contribs,
                "solubility_limit": salt.solubility,
                "effective_solubility_limit": effective_limit,
                "solubility_hit": sname in solubility_hits,
            })

    # --- Verification: achieved concentrations ---
    # Sum nutrient contributions across ALL salts in ALL stocks
    achieved_g_per_L = {n: 0.0 for n in targets}
    for sname, g_per_L in salt_amounts.items():
        salt = salt_objects[sname]
        for nutrient in achieved_g_per_L:
            if nutrient in salt.nutrients:
                achieved_g_per_L[nutrient] += g_per_L * salt.nutrients[nutrient]

    verifications = []
    for nutrient in targets:
        target_pct = targets[nutrient]
        achieved_pct = achieved_g_per_L[nutrient] / 10.0
        if target_pct > 0:
            deviation_pct = (achieved_pct - target_pct) / target_pct * 100.0
        else:
            deviation_pct = 0.0
        passed = abs(deviation_pct) <= 5.0
        verifications.append({
            "nutrient": nutrient,
            "target_pct": round(target_pct, 4),
            "achieved_pct": round(achieved_pct, 4),
            "deviation_pct": round(deviation_pct, 2),
            "passed": passed,
        })

    # --- Tank PPMs per dose ---
    tank_ppms = {}
    for nutrient in targets:
        ppm = achieved_g_per_L[nutrient] * dose_L / tank_volume_L * 1000.0
        tank_ppms[nutrient] = round(ppm, 2)

    # --- All nutrient totals (including non-targeted: S, SO4, N, P, etc.) ---
    all_nutrients = {}
    for sname, g_per_L in salt_amounts.items():
        salt = salt_objects[sname]
        for n, frac in salt.nutrients.items():
            all_nutrients[n] = all_nutrients.get(n, 0.0) + g_per_L * frac

    # --- Warnings ---
    for sname in sorted(solubility_hits):
        salt = salt_objects[sname]
        eff = salt.solubility * solubility_buffer
        warnings.append(
            f"\u26a0 {sname} ({salt.formula}): capped at buffered limit "
            f"{eff:.1f} g/L ({solubility_buffer*100:.0f}% of max {salt.solubility:.0f} g/L). "
            f"Increase stock volume or reduce target to stay within this buffer."
        )

    for v in verifications:
        if not v["passed"]:
            warnings.append(
                f"\u26a0 {v['nutrient']}: deviation {v['deviation_pct']:+.2f}% "
                f"exceeds \u00b15% tolerance "
                f"(target {v['target_pct']:.2f}%, achieved {v['achieved_pct']:.2f}%)"
            )

    if converged_at >= max_iter:
        warnings.append(
            "\u26a0 Algorithm did not fully converge within "
            f"{max_iter} iterations. Results may be approximate."
        )

    return {
        "stocks": stocks,
        "verifications": verifications,
        "tank_ppms": tank_ppms,
        "warnings": warnings,
        "all_nutrients_g_per_L": {k: round(v, 4) for k, v in all_nutrients.items()},
        "iterations": converged_at,
    }
