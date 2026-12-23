"""Headless tests against the original dashboard serial parser."""
import importlib.util
import pathlib
import queue
import unittest

path = pathlib.Path(__file__).resolve().parents[1] / "dashboard" / "ev_dashboard.py"
spec = importlib.util.spec_from_file_location("ev_dashboard", path)
dashboard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dashboard)


class ParserTests(unittest.TestCase):
    def setUp(self):
        self.q = queue.Queue()
        self.reader = dashboard.SerialReader("unused", 115200, self.q)

    def test_telemetry(self):
        self.reader._process_line(
            "Throttle      : 47.00%  Rider Load   : 70.00kg  Ambient Temp : 30.00C "
            " Current      : 16.000A  Bat Temp     : 30.800C  C-Rate       : 0.2377C "
            " Speed        : 36.000km/h  Power        : 832.00W  SoC          : 96.100% "
            " Regen Active : NO"
        )
        entry = self.q.get_nowait()
        self.assertEqual(entry["type"], "telemetry")
        self.assertEqual(entry["throttle"], 47.0)
        self.assertEqual(entry["bat_temp"], 30.8)
        self.assertEqual(entry["soc"], 96.1)
        self.assertFalse(entry["regen"])

    def test_regeneration(self):
        self.reader._process_line(
            "Throttle : 0.00% Rider Load : 70.00kg Ambient Temp : 30.00C "
            "Current : -10.000A Bat Temp : 31.000C C-Rate : -0.1486C "
            "Speed : 29.000km/h Power : -520.00W SoC : 96.000% Regen Active : YES"
        )
        entry = self.q.get_nowait()
        self.assertEqual(entry["current"], -10.0)
        self.assertTrue(entry["regen"])
        self.assertLess(entry["power"], 0)

    def test_diagnosis(self):
        for line in [
            "========== 5-MINUTE DIAGNOSIS REPORT ==========",
            "AA  confidence : 61.7%",
            "SHS confidence : 38.3%",
            "Dominant       : AA (61.7%)",
            "Payload est.   : 125.0 kg",
            "Payload %      : 104.2%",
            "Overload       : YES",
            "Combined result: Overload + Aggressive Acceleration",
            "Thermal        : WARNING  - AA heating battery (dT=0.80 C/5min)",
            "================================================",
        ]:
            self.reader._process_line(line)
        entry = self.q.get_nowait()
        self.assertEqual(entry["type"], "diagnosis")
        self.assertEqual(entry["dominant"], "AA")
        self.assertTrue(entry["overload"])
        self.assertEqual(entry["payload_kg"], 125.0)
        self.assertIn("WARNING", entry["thermal"])

    def test_ignored_non_telemetry(self):
        self.reader._process_line("-----------------------------")
        self.reader._process_line("Simulation started.")
        self.assertTrue(self.q.empty())


if __name__ == "__main__":
    unittest.main()
