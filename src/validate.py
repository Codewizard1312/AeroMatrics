import pandas as pd,numpy as np
from .common import *
def check():
    f=pd.read_csv(path('FactFlights')); t=pd.read_csv(path('FactTraffic')); c=pd.read_csv(path('FactDelayCause')); e=pd.read_csv(path('FactEconomics'))
    tests={}
    tests['flight_key_unique']=bool(f.FlightKey.is_unique)
    tests['traffic_key_unique']=bool(t.TrafficKey.is_unique)
    tests['eligible_semantics']=bool(((f.IsCancelled==0)&(f.IsDiverted==0)&f.ArrivalDelayMin.notna()).astype(int).equals(f.IsArrivalEligible))
    tests['arrival_delay_excluded']=bool(f.loc[f.IsArrivalEligible==0,'ArrivalDelayMin'].isna().all())
    tests['delayed_semantics']=bool((f.loc[f.IsArrivalEligible==1,'ArrivalDelayMin'].ge(15).astype(int)==f.loc[f.IsArrivalEligible==1,'IsDelayed']).all())
    tests['valid_capacity']=bool(((t.Seats>=0)&(t.Passengers>=0)&(t.Departures>=0)&(t.Passengers<=t.Seats)).all())
    tests['cause_keys']=bool(c.FlightKey.isin(f.FlightKey).all() and not c.duplicated(['FlightKey','Cause']).any())
    tests['positive_cause']=bool((c.DelayMinutes>=0).all())
    tests['cause_on_delayed_only']=bool(c.FlightKey.isin(f.loc[f.IsDelayed==1,'FlightKey']).all())
    tests['economic_identity']=bool(np.allclose(e.RevenueUSD-e.OperatingCostUSD,e.ProfitUSD,atol=.001))
    tests['economic_evidence']=bool(e.Evidence.eq('SIMULATED').all() and e.EconomicsKey.is_unique)
    tests['dimension_keys']=True
    for table,col in [('DimAirline','Airline'),('DimRoute','Route'),('DimOriginAirport','Origin'),('DimDestinationAirport','Destination'),('DimAircraftType','AircraftType')]:
        d=pd.read_csv(path(table)); tests['dimension_keys'] &= bool(d[col].is_unique and f[col].isin(d[col]).all() and t[col].isin(d[col]).all())
    public=pd.read_csv(path('FactNationalPassenger')); tests['public_separate_scope']=bool(len(public)==48 and public.Evidence.eq('PUBLIC').all() and 'Route' not in public)
    res={'rows':{'flights':len(f),'traffic':len(t),'cause':len(c),'economics':len(e),'public_months':len(public)},'checks':tests}
    write_json(ROOT/'docs/data-quality.json',res)
    if not all(tests.values()): raise AssertionError([k for k,v in tests.items() if not v])
    return res
