import unittest,sqlite3,pandas as pd
from src.common import *
class SQLTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db=sqlite3.connect(ROOT/'data/aerometrics.sqlite')
        cls.f=pd.read_csv(path('FactFlights'));cls.t=pd.read_csv(path('FactTraffic'))
    @classmethod
    def tearDownClass(cls): cls.db.close()
    def test_gate(self):
        self.assertTrue(all(r[0]==0 for r in self.db.execute('SELECT failures FROM quality_checks')))
    def test_sql_total_oracle(self):
        q=self.db.execute('SELECT SUM(scheduled),SUM(cancelled),SUM(eligible),SUM(on_time),SUM(delayed) FROM monthly_operations').fetchone()
        f=self.f;e=f[f.IsArrivalEligible==1]
        self.assertEqual(q,(len(f),int(f.IsCancelled.sum()),len(e),int((e.ArrivalDelayMin<15).sum()),int(e.IsDelayed.sum())))
    def test_weighted_lf(self):
        q=self.db.execute('SELECT SUM(passengers)*1.0/NULLIF(SUM(seats),0) FROM monthly_traffic').fetchone()[0]
        self.assertAlmostEqual(q,self.t.Passengers.sum()/self.t.Seats.sum(),places=10)
    def test_month_route_slice(self):
        x=self.t.iloc[12]; a=self.t.query("Month==@x.Month and Airline==@x.Airline and Route==@x.Route")
        q=self.db.execute('SELECT passengers,seats,seat_load_factor FROM monthly_traffic WHERE Month=? AND Airline=? AND Route=?',(x.Month,x.Airline,x.Route)).fetchone()
        self.assertEqual(q[:2],(a.Passengers.sum(),a.Seats.sum()));self.assertAlmostEqual(q[2],a.Passengers.sum()/a.Seats.sum())
    def test_airport_movements(self):
        q=self.db.execute('SELECT SUM(departures),SUM(arrivals),SUM(movements) FROM monthly_airport').fetchone()
        f=self.f;dep=int((f.IsCancelled==0).sum());arr=int(((f.IsCancelled==0)&(f.IsDiverted==0)).sum())
        self.assertEqual(q,(dep,arr,dep+arr))
    def test_no_data(self):
        self.assertIsNone(self.db.execute("SELECT SUM(passengers)/NULLIF(SUM(seats),0) FROM monthly_traffic WHERE Month='1900-01-01'").fetchone()[0])
