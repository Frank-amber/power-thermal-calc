"""Command-line interface for power-thermal-calc."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from power_thermal_calc import (
    DEVICE_PRESETS,
    __version__,
    estimate_forced_heatsink_rth,
    solve_thermal_network,
)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="thermal-calc", description="Power-electronics thermal & heatsink CLI")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_solve = sub.add_parser("solve", help="Solve coupled electro-thermal steady state")
    p_solve.add_argument("--preset", choices=sorted(DEVICE_PRESETS), default="SIC_1200V_40MOHM")
    p_solve.add_argument("--i-rms", type=float, required=True)
    p_solve.add_argument("--v-bus", type=float, default=540.0)
    p_solve.add_argument("--f-sw", type=float, default=16000.0)
    p_solve.add_argument("--rth-cs", type=float, default=0.25)
    p_solve.add_argument("--rth-sa", type=float, default=0.22)
    p_solve.add_argument("--t-amb", type=float, default=40.0)
    p_solve.add_argument("--switches", type=int, default=6)

    p_hs = sub.add_parser("heatsink", help="Estimate forced-convection heatsink R_th_sa")
    p_hs.add_argument("--fins", type=int, required=True)
    p_hs.add_argument("--height", type=float, required=True)
    p_hs.add_argument("--length", type=float, required=True)
    p_hs.add_argument("--gap", type=float, required=True)
    p_hs.add_argument("--velocity", type=float, required=True)
    p_hs.add_argument("--thickness", type=float, default=2.0)
    p_hs.add_argument("--k-metal", type=float, default=160.0)

    args = parser.parse_args(argv)
    if args.cmd == "solve":
        res = solve_thermal_network(
            spec=DEVICE_PRESETS[args.preset],
            i_rms_a=args.i_rms,
            v_bus_v=args.v_bus,
            f_sw_hz=args.f_sw,
            r_th_cs_c_per_w=args.rth_cs,
            r_th_sa_c_per_w=args.rth_sa,
            t_ambient_c=args.t_amb,
            num_switches=args.switches,
        )
        print(json.dumps(res.to_dict(), indent=2))
        return 0 if res.within_limits else 2
    if args.cmd == "heatsink":
        res = estimate_forced_heatsink_rth(
            fin_count=args.fins,
            fin_height_mm=args.height,
            fin_length_mm=args.length,
            channel_gap_mm=args.gap,
            air_velocity_m_s=args.velocity,
            fin_thickness_mm=args.thickness,
            k_metal_w_mk=args.k_metal,
        )
        print(json.dumps(res, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
