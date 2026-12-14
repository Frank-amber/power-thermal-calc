"""Semiconductor switching/conduction losses & coupled electro-thermal network solver."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class SemiconductorSpec:
    rds_on_25c_ohm: float
    rds_temp_coeff: float
    e_on_mj: float
    e_off_mj: float
    v_ref_v: float
    i_ref_a: float
    r_th_jc_c_per_w: float
    tj_max_c: float = 150.0


DEVICE_PRESETS: Dict[str, SemiconductorSpec] = {
    "SIC_1200V_40MOHM": SemiconductorSpec(0.040, 0.0045, 0.30, 0.18, 600.0, 20.0, 0.65, 175.0),
    "SIC_650V_25MOHM": SemiconductorSpec(0.025, 0.0040, 0.14, 0.09, 400.0, 25.0, 0.55, 175.0),
    "MOSFET_650V_60MOHM": SemiconductorSpec(0.060, 0.0070, 0.45, 0.25, 400.0, 15.0, 0.80, 150.0),
}


@dataclass(frozen=True)
class ThermalResult:
    conduction_loss_w: float
    switching_loss_w: float
    total_device_loss_w: float
    total_system_loss_w: float
    t_sink_c: float
    t_case_c: float
    t_junction_c: float
    thermal_margin_c: float
    within_limits: bool

    def to_dict(self) -> Dict[str, object]:
        return {
            "conduction_loss_w": round(self.conduction_loss_w, 3),
            "switching_loss_w": round(self.switching_loss_w, 3),
            "total_device_loss_w": round(self.total_device_loss_w, 3),
            "total_system_loss_w": round(self.total_system_loss_w, 3),
            "t_sink_c": round(self.t_sink_c, 2),
            "t_case_c": round(self.t_case_c, 2),
            "t_junction_c": round(self.t_junction_c, 2),
            "thermal_margin_c": round(self.thermal_margin_c, 2),
            "within_limits": self.within_limits,
        }


def estimate_switch_losses(
    spec: SemiconductorSpec,
    i_rms_a: float,
    v_bus_v: float,
    f_sw_hz: float,
    tj_c: float = 100.0,
    i_sw_avg_a: float | None = None,
) -> tuple[float, float]:
    if i_rms_a < 0 or v_bus_v < 0 or f_sw_hz < 0:
        raise ValueError("Operating parameters must be non-negative")
    rds_t = max(spec.rds_on_25c_ohm * (1.0 + spec.rds_temp_coeff * (tj_c - 25.0)), spec.rds_on_25c_ohm * 0.5)
    p_cond = (i_rms_a ** 2) * rds_t
    i_sw = i_sw_avg_a if i_sw_avg_a is not None else i_rms_a
    v_scale = v_bus_v / spec.v_ref_v if spec.v_ref_v > 0 else 1.0
    i_scale = i_sw / spec.i_ref_a if spec.i_ref_a > 0 else 1.0
    p_sw = (spec.e_on_mj + spec.e_off_mj) * 1e-3 * v_scale * i_scale * f_sw_hz
    return p_cond, p_sw


def solve_thermal_network(
    spec: SemiconductorSpec,
    i_rms_a: float,
    v_bus_v: float,
    f_sw_hz: float,
    r_th_cs_c_per_w: float,
    r_th_sa_c_per_w: float,
    t_ambient_c: float = 40.0,
    num_switches: int = 6,
    max_iter: int = 40,
    tol_c: float = 1e-3,
) -> ThermalResult:
    if num_switches < 1:
        raise ValueError("num_switches must be >= 1")
    tj = t_ambient_c + 20.0
    p_cond = p_sw = p_dev = p_sys = 0.0
    t_sink = t_case = tj
    for _ in range(max_iter):
        p_cond, p_sw = estimate_switch_losses(spec, i_rms_a, v_bus_v, f_sw_hz, tj_c=tj)
        p_dev = p_cond + p_sw
        p_sys = p_dev * num_switches
        t_sink = t_ambient_c + p_sys * r_th_sa_c_per_w
        t_case = t_sink + p_dev * r_th_cs_c_per_w
        tj_next = t_case + p_dev * spec.r_th_jc_c_per_w
        if abs(tj_next - tj) < tol_c:
            tj = tj_next
            break
        tj = 0.5 * tj + 0.5 * tj_next
    margin = spec.tj_max_c - tj
    return ThermalResult(
        conduction_loss_w=p_cond,
        switching_loss_w=p_sw,
        total_device_loss_w=p_dev,
        total_system_loss_w=p_sys,
        t_sink_c=t_sink,
        t_case_c=t_case,
        t_junction_c=tj,
        thermal_margin_c=margin,
        within_limits=margin >= 0.0,
    )
