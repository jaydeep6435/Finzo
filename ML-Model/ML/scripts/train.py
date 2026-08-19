"""
Thin Launcher Script for Propensity Model Training.
"""

import sys
import os

# Add ML directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from propensity.train_models import train_and_evaluate_all_models

if __name__ == "__main__":
    train_and_evaluate_all_models()
