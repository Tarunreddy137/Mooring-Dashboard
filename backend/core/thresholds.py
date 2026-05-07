"""
Centralised alert threshold constants.
Override via environment variables or the sidebar in the frontend.
"""

MBL_PER_LINE_N: float = 2.0e6   # Minimum Breaking Load per mooring line [N]

# Wind
AMBER_WIND_MS: float = 15.0
RED_WIND_MS:   float = 20.0

# Significant wave height
AMBER_HS_M: float = 3.0
RED_HS_M:   float = 4.0

# Ocean current
AMBER_CUR_MS: float = 1.0
RED_CUR_MS:   float = 1.5

# Mooring line tension (fraction of MBL)
AMBER_T_FRAC: float = 0.55
RED_T_FRAC:   float = 0.70

# Docking crosswind
AMBER_CROSSWIND_MS: float = 5.0
RED_CROSSWIND_MS:   float = 8.0

# Docking crosscurrent
AMBER_CROSSCUR_MS: float = 0.4
RED_CROSSCUR_MS:   float = 0.7

# Under-keel clearance (inverted — lower is worse)
AMBER_UKC_M: float = 1.5
RED_UKC_M:   float = 0.8

# 6DOF motion limits
DOF_THRESHOLDS: dict = {
    "surge_m":   {"amber": 0.5, "red": 1.0},
    "sway_m":    {"amber": 0.3, "red": 0.8},
    "heave_m":   {"amber": 0.4, "red": 0.8},
    "roll_deg":  {"amber": 3.0, "red": 6.0},
    "pitch_deg": {"amber": 2.0, "red": 4.0},
    "yaw_deg":   {"amber": 1.0, "red": 2.5},
}
