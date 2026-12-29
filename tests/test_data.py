import unittest,pandas as pd,numpy as np
from src.common import *
from src.validate import check
class DataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.f=pd.read_csv(path('FactFlights'));cls.t=pd.read_csv(path('FactTraffic'))
    def test_quality(self): self.assertTrue(all(check()['checks'].values()))
    def test_demo_scope(self):
        self.assertEqual(self.f.Date.min(),'2023-01-01');self.assertEqual(self.f.Date.max(),'2025-12-31')
        self.assertEqual(len(pd.to_datetime(self.f.Date).unique()),1096)
        self.assertEqual(self.f.Evidence.unique().tolist(),['SIMULATED'])
    def test_negative_early_arrivals(self): self.assertTrue((self.f.ArrivalDelayMin<0).any())
    def test_rate_eligibility(self):
        el=self.f[self.f.IsArrivalEligible==1];self.assertEqual(int((el.ArrivalDelayMin<15).sum()+el.IsDelayed.sum()),len(el))
    def test_public_series(self):
        d=pd.read_csv(path('FactNationalPassenger'));self.assertEqual(len(d),48);self.assertEqual(d.Month.iloc[0],'2022-01-01');self.assertEqual(d.Month.iloc[-1],'2025-12-01')
        self.assertAlmostEqual(d.query("Month=='2025-07-01'").PassengersMillions.iloc[0],92.2)
        self.assertEqual(d.Evidence.unique().tolist(),['PUBLIC'])
