"""In-memory salt database for common aquarium fertilizer salts."""

from models import Salt

# Nutrient fractions derived from molecular weights:
#   KH2PO4       (136.086): K=39.098/136.086, P=30.974/136.086, PO4=94.97/136.086
#   MgSO4·7H2O  (246.47):  Mg=24.305/246.47, S=32.06/246.47, SO4=96.056/246.47
#   Mg(NO3)2·6H2O (256.451): Mg=24.305/256.451, N=28.014/256.451, NO3=124.01/256.451
#   K2SO4        (174.27):  K=78.196/174.27, S=32.06/174.27, SO4=96.056/174.27
#   KNO3         (101.103): K=39.098/101.103, N=14.007/101.103, NO3=62.005/101.103

SALTS = {
    "MKP": Salt(
        name="MKP",
        formula="KH2PO4",
        mw=136.086,
        nutrients={"K": 0.2873, "P": 0.2276, "PO4": 0.6979},
        solubility=230.0,
    ),
    "Epsom Salt": Salt(
        name="Epsom Salt",
        formula="MgSO4·7H2O",
        mw=246.47,
        nutrients={"Mg": 0.0986, "S": 0.1301, "SO4": 0.3897},
        solubility=355.0,
    ),
    "Magnesium Nitrate": Salt(
        name="Magnesium Nitrate",
        formula="Mg(NO3)2·6H2O",
        mw=256.451,
        nutrients={"Mg": 0.0948, "N": 0.1093, "NO3": 0.4836},
        solubility=660.0,
    ),
    "Potassium Sulphate": Salt(
        name="Potassium Sulphate",
        formula="K2SO4",
        mw=174.27,
        nutrients={"K": 0.4487, "S": 0.1840, "SO4": 0.5513},
        solubility=111.0,
    ),
    "Potassium Nitrate": Salt(
        name="Potassium Nitrate",
        formula="KNO3",
        mw=101.103,
        nutrients={"K": 0.3867, "N": 0.1386, "NO3": 0.6133},
        solubility=360.0,
    ),
}


def get_salt(name):
    """Return a Salt by name. Raises KeyError if not found."""
    return SALTS[name]


def list_salts():
    """Return list of all salt names."""
    return list(SALTS.keys())


def get_available_nutrients():
    """Return sorted list of all nutrients present across all salts."""
    nutrients = set()
    for salt in SALTS.values():
        nutrients.update(salt.nutrients.keys())
    # Put common target nutrients first
    priority = ["NO3", "PO4", "K", "Mg"]
    rest = sorted(nutrients - set(priority))
    return priority + rest


def get_salts_for_nutrient(nutrient):
    """Return list of salt names that provide the given nutrient."""
    return [name for name, salt in SALTS.items() if nutrient in salt.nutrients]


def get_salt_options_for_nutrient(nutrient):
    """Return list of salt selection strings for a nutrient dropdown.

    Includes individual salts and practical combined options (with ' + ' separator).
    """
    matching = get_salts_for_nutrient(nutrient)
    options = list(matching)
    # Add combined K2SO4+KNO3 option for K
    if nutrient == "K":
        if "Potassium Sulphate" in matching and "Potassium Nitrate" in matching:
            options.append("Potassium Sulphate + Potassium Nitrate")
    return options
