
import numpy as np
# -----------------------------
# Simulation settings
# -----------------------------
N_SIM = 10000
TIME_HORIZON = 300
TIME_GRID = np.linspace(0, TIME_HORIZON, 200)

# -----------------------------
# Component failure rates
# Exponential distribution:
# mean lifetime = 1 / lambda
# -----------------------------
LAMBDAS = [0.01, 0.015, 0.02]

# ----------------------------------------
# Failure time distribution configuration
# ----------------------------------------
# Choose "exponential" or "weibull"
FAILURE_DISTRIBUTION = "weibull"

# Weibull parameters (used only when FAILURE_DISTRIBUTION == "weibull")
# shape k controls hazard trend:
#   k < 1: decreasing hazard, k = 1: constant hazard, k > 1: increasing hazard
# scale eta controls characteristic lifetime
WEIBULL_SHAPES = [1.5, 1.8, 2.0]
WEIBULL_SCALES = [120.0, 90.0, 70.0]

# -----------------------------
# Maintenance settings
# -----------------------------
C_PREVENTIVE = 100
C_CORRECTIVE = 300
C_DOWNTIME = 1000

# Candidate preventive replacement intervals
INTERVALS = np.arange(10, 151, 10)

# Random seed for reproducibility
RANDOM_SEED = 42
