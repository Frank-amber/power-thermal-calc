"""power_thermal_calc - Electro-thermal loss solver & forced-convection heatsink calculator."""

from power_thermal_calc.heatsink import estimate_forced_heatsink_rth
from power_thermal_calc.losses import (
    DEVICE_PRESETS,
    SemiconductorSpec,
    ThermalResult,
    estimate_switch_losses,
    solve_thermal_network,
)

__version__ = "0.1.0"
__all__ = [
    "__version__",
    "DEVICE_PRESETS",
    "SemiconductorSpec",
    "ThermalResult",
    "estimate_switch_losses",
    "solve_thermal_network",
    "estimate_forced_heatsink_rth",
]
