import unittest,pandas as pd,numpy as np
from src.ingest import normalize_flights,normalize_traffic
class SourceIngestTest(unittest.TestCase):
    def test_bts_fixture(self):
        f=pd.DataFrame(dict(FlightDate=['2025-01-01','2025-01-01','2025-01-02'],Reporting_Airline=['XX']*3,Origin=['ABC']*3,Dest=['DEF']*3,Flight_Number_Reporting_Airline=[1,2,3],CRSDepTime=[2400,615,800],Distance=[500]*3,Cancelled=[0,1,0],Diverted=[0,0,1],ArrDelay=[-4,np.nan,4],DepDelay=[-5,np.nan,6],ActualElapsedTime=[80,np.nan,85]))
        a,c=normalize_flights(f);self.assertEqual(a.IsArrivalEligible.tolist(),[1,0,0]);self.assertEqual(a.ScheduledHour.tolist(),[0,6,8]);self.assertTrue(a.ArrivalDelayMin.iloc[1:].isna().all())
    def test_duplicate_keys(self):
        f=pd.DataFrame(dict(FlightDate=['2025-01-01']*2,Reporting_Airline=['XX']*2,Origin=['ABC']*2,Dest=['DEF']*2,Flight_Number_Reporting_Airline=[1]*2,CRSDepTime=[400]*2,Distance=[500]*2,Cancelled=[0]*2,Diverted=[0]*2,ArrDelay=[-4]*2,DepDelay=[-5]*2,ActualElapsedTime=[80]*2))
        with self.assertRaises(ValueError):normalize_flights(f)
    def test_t100_fixture(self):
        x=pd.DataFrame(dict(Year=[2025],Month=[1],UniqueCarrier=['XX'],Origin=['ABC'],Dest=['DEF'],AircraftType=[1],Class=['F'],Passengers=[100],Seats=[200],DepPerformed=[1],Distance=[300],RampTime=[90]))
        t=normalize_traffic(x);self.assertEqual(t.RPM.iloc[0],30000);self.assertEqual(t.ASM.iloc[0],60000)
