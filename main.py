#!/usr/bin/env python3
"""Aquarium Fertilizer Stock Solution Calculator — entry point."""

import tkinter as tk
from gui import FertCalcGUI


def main():
    root = tk.Tk()
    FertCalcGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
