import unittest,pandas as pd,numpy as np
from src.common import *
from src.scenario_engine import economics
class ScenarioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.t=pd.read_csv(path('FactTraffic')).head(50)
    def test_baseline_identity(self):
        a=economics(self.t);b=economics(self.t,fare_change=0,fuel_change=0,capacity_change=0)
        self.assertTrue(np.allclose(a.ProfitUSD,b.ProfitUSD))
        self.assertTrue(np.allclose(a.RevenueUSD-a.OperatingCostUSD,a.ProfitUSD))
    def test_fuel_stress(self):
        a=economics(self.t);b=economics(self.t,fuel_change=.15)
        self.assertTrue(np.allclose(b.FuelUSD,1.15*a.FuelUSD));self.assertTrue((b.ProfitUSD<=a.ProfitUSD).all())
    def test_capacity(self):
        a=economics(self.t,capacity_change=.2)
        self.assertTrue((a.ScenarioPassengers<=a.ScenarioSeats).all())
        self.assertTrue(np.allclose(a.ScenarioRPM,a.ScenarioPassengers*self.t.DistanceMiles))
    def test_no_capacity(self):
        a=economics(self.t,capacity_change=-1)
        self.assertTrue(a.BreakEvenLF.isna().all())
    def test_emissions_assumption(self):
        a=economics(self.t)
        self.assertTrue(np.allclose(a.CO2Kg,a.FuelGallons*9.75))
