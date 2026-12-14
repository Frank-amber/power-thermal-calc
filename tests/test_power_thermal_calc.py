import io
import json
import unittest
from contextlib import redirect_stdout

from power_thermal_calc import DEVICE_PRESETS, estimate_forced_heatsink_rth, solve_thermal_network
from power_thermal_calc.cli import main


class TestPowerThermalCalc(unittest.TestCase):
    def test_solve_within_limits(self):
        res = solve_thermal_network(
            spec=DEVICE_PRESETS["SIC_1200V_40MOHM"],
            i_rms_a=15.0,
            v_bus_v=540.0,
            f_sw_hz=16000.0,
            r_th_cs_c_per_w=0.25,
            r_th_sa_c_per_w=0.22,
            t_ambient_c=40.0,
        )
        self.assertTrue(res.within_limits)
        self.assertGreater(res.t_junction_c, res.t_case_c)

    def test_thermal_overload(self):
        res = solve_thermal_network(
            spec=DEVICE_PRESETS["MOSFET_650V_60MOHM"],
            i_rms_a=40.0,
            v_bus_v=540.0,
            f_sw_hz=20000.0,
            r_th_cs_c_per_w=0.35,
            r_th_sa_c_per_w=0.55,
            t_ambient_c=50.0,
        )
        self.assertFalse(res.within_limits)

    def test_airflow_reduces_rth(self):
        low = estimate_forced_heatsink_rth(16, 30, 140, 5, 1.5)
        high = estimate_forced_heatsink_rth(16, 30, 140, 5, 5.0)
        self.assertLess(high["r_th_sa_c_per_w"], low["r_th_sa_c_per_w"])

    def test_cli(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["solve", "--i-rms", "14", "--v-bus", "540"])
        self.assertEqual(code, 0)
        self.assertTrue(json.loads(buf.getvalue())["within_limits"])


if __name__ == "__main__":
    unittest.main()
