from dataclasses import dataclass, field


@dataclass
class Salt:
    name: str
    formula: str
    mw: float
    nutrients: dict  # nutrient_name -> mass fraction (0.0 - 1.0)
    solubility: float  # g/L in water at ~20°C
