#!/usr/bin/env python3
"""Verification script showing the reviewer's error in PPM calculation."""

from calculator import calculate_stock_solutions
from salt_db import get_salt

result = calculate_stock_solutions(
    targets={"NO3": 6.0, "PO4": 1.5, "K": 7.0, "Mg": 1.95},
    salt_assignments={
        "NO3": ["Magnesium Nitrate"],
        "PO4": ["MKP"],
        "K": ["Potassium Sulphate", "Potassium Nitrate"],
        "Mg": ["Epsom Salt"],
    },
    stock_volume_ml=500,
    tank_volume_L=165,
    dose_ml=5,
)

print("=" * 75)
print("DETAILED BREAKDOWN — per stock bottle, per nutrient")
print("=" * 75)
print()

for s in result["stocks"]:
    salt = get_salt(s["salt_name"])
    salt_gL = s["g_per_L"]
    print(f"Stock: {s['nutrient']:5s} | Salt: {s['salt_name']} at {salt_gL:.2f} g/L (salt)")
    for nut, frac in salt.nutrients.items():
        nut_gL = salt_gL * frac
        ppm = nut_gL * 0.005 / 165 * 1000
        print(f"  -> {nut:4s}: {salt_gL:.2f} g/L salt x {frac:.4f} fraction "
              f"= {nut_gL:.2f} g/L nutrient  ->  PPM = {ppm:.3f}")
    print()

# Sum PPMs across all bottles
print("=" * 75)
print("TOTAL PPM per nutrient (summing across ALL stock bottles)")
print("=" * 75)
ppms = {}
for s in result["stocks"]:
    salt = get_salt(s["salt_name"])
    salt_gL = s["g_per_L"]
    for nut, frac in salt.nutrients.items():
        nut_gL = salt_gL * frac
        ppm = nut_gL * 0.005 / 165 * 1000
        ppms[nut] = ppms.get(nut, 0) + ppm

for nut in ["NO3", "PO4", "K", "Mg", "N", "P", "S", "SO4"]:
    if nut in ppms:
        print(f"  {nut:4s}: {ppms[nut]:.2f} ppm")

print()
print("=" * 75)
print("REVIEWER ERROR ANALYSIS")
print("=" * 75)
print()
print("The reviewer used SALT g/L directly as if it were NUTRIENT g/L.")
print("This is WRONG because only a fraction of each salt's mass is the target nutrient.")
print()

# NO3
print("NO3:")
print(f"  Reviewer:  (78.09 + 36.25) * 5/165           = {(78.09+36.25)*5/165:.2f} ppm  <-- WRONG")
no3_correct = 78.09 * 0.4836 + 36.25 * 0.6133
print(f"  Correct:   (78.09*0.4836 + 36.25*0.6133) * 5/165*1000")
print(f"           = ({78.09*0.4836:.2f} + {36.25*0.6133:.2f}) * 5/165000")
print(f"           = {no3_correct:.2f} g/L of NO3  ->  PPM = {no3_correct*5/165000*1000000:.2f}")
print()

# PO4
print("PO4:")
print(f"  Reviewer:  21.49 * 5/165                      = {21.49*5/165:.2f} ppm  <-- WRONG")
po4_correct = 21.49 * 0.6979
print(f"  Correct:   21.49*0.6979 * 5/165*1000")
print(f"           = {po4_correct:.2f} g/L of PO4  ->  PPM = {po4_correct*5/165000*1000000:.2f}")
print()

# K
print("K:")
print(f"  Reviewer:  (111+21.49+36.25) * 5/165          = {(111+21.49+36.25)*5/165:.2f} ppm  <-- WRONG")
k_correct = 111 * 0.4487 + 21.49 * 0.2873 + 36.25 * 0.3867
print(f"  Correct:   (111*0.4487 + 21.49*0.2873 + 36.25*0.3867) * 5/165*1000")
print(f"           = ({111*0.4487:.2f} + {21.49*0.2873:.2f} + {36.25*0.3867:.2f}) g/L of K")
print(f"           = {k_correct:.2f} g/L  ->  PPM = {k_correct*5/165000*1000000:.2f}")
print()

# Mg
print("Mg:")
print(f"  Reviewer:  (122.69+78.09) * 5/165             = {(122.69+78.09)*5/165:.2f} ppm  <-- WRONG")
mg_correct = 122.69 * 0.0986 + 78.09 * 0.0948
print(f"  Correct:   (122.69*0.0986 + 78.09*0.0948) * 5/165*1000")
print(f"           = ({122.69*0.0986:.2f} + {78.09*0.0948:.2f}) g/L of Mg")
print(f"           = {mg_correct:.2f} g/L  ->  PPM = {mg_correct*5/165000*1000000:.2f}")
print()

# Cross-check with original user values
print("=" * 75)
print("CROSS-CHECK with original user reference values")
print("=" * 75)
print("  User's original spec:  NO3=1.82  PO4=0.45  K=2.12  Mg=0.59")
print(f"  Our calculator:        NO3={ppms.get('NO3',0):.2f}  PO4={ppms.get('PO4',0):.2f}  K={ppms.get('K',0):.2f}  Mg={ppms.get('Mg',0):.2f}")
print()
print("  Manual verification:   6% stock = 60g/L nutrient")
print(f"    60 g/L * 0.005L / 165L * 1000 = {60*0.005/165*1000:.2f} ppm  (matches NO3=1.82)")
