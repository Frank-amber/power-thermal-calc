"""Forced-convection parallel-plate finned heatsink thermal resistance estimator."""

from __future__ import annotations

import math
from typing import Dict


def estimate_forced_heatsink_rth(
    fin_count: int,
    fin_height_mm: float,
    fin_length_mm: float,
    channel_gap_mm: float,
    air_velocity_m_s: float,
    fin_thickness_mm: float = 2.0,
    k_metal_w_mk: float = 160.0,
) -> Dict[str, float]:
    """Estimate forced-convection heatsink R_th_sa (C/W) using flat-channel correlations."""
    if min(fin_count, fin_height_mm, fin_length_mm, channel_gap_mm, air_velocity_m_s) <= 0:
        raise ValueError("All geometric and airflow parameters must be > 0")

    nu_air = 1.80e-5
    k_air = 0.028
    pr_air = 0.705

    L = fin_length_mm * 1e-3
    H = fin_height_mm * 1e-3
    s = channel_gap_mm * 1e-3
    t = fin_thickness_mm * 1e-3

    dh = (2.0 * s * H) / (s + H)
    re = (air_velocity_m_s * dh) / nu_air

    if re < 2300.0:
        gz = (dh / L) * re * pr_air
        nu_nusselt = 7.54 + (0.03 * gz) / (1.0 + 0.016 * (gz ** (2.0 / 3.0)))
    else:
        nu_nusselt = 0.023 * (re ** 0.8) * (pr_air ** 0.4)

    h_conv = nu_nusselt * k_air / dh
    m = math.sqrt((2.0 * h_conv) / (k_metal_w_mk * t))
    mH = m * H
    eta_fin = math.tanh(mH) / mH if mH > 1e-6 else 1.0

    area_fins = fin_count * (2.0 * H * L)
    area_base = max(fin_count - 1, 1) * s * L
    effective_area = area_base + eta_fin * area_fins
    r_th_sa = 1.0 / (h_conv * effective_area)

    return {
        "reynolds": round(re, 1),
        "nusselt": round(nu_nusselt, 2),
        "h_conv_w_m2k": round(h_conv, 2),
        "fin_efficiency": round(eta_fin, 3),
        "effective_area_cm2": round(effective_area * 1e4, 2),
        "r_th_sa_c_per_w": round(r_th_sa, 4),
    }
