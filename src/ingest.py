"""Import user-supplied BTS CSV exports. No external download is assumed."""
import pandas as pd
import numpy as np
import hashlib
from pathlib import Path
from .common import ROOT,sha

def read_files(paths):
    frames=[]
    for p in paths:
        p=Path(p); d=pd.read_csv(p,low_memory=False); d.columns=d.columns.str.strip()
        frames.append(d)
    if not frames: raise ValueError('No source files')
    return pd.concat(frames,ignore_index=True)
def field(df,*names,required=True):
    for n in names:
        if n in df: return df[n]
    if required: raise ValueError('Missing required BTS column: '+str(names))
    return pd.Series(np.nan,index=df.index)
def normalize_flights(raw):
    f=pd.DataFrame()
    f['Date']=pd.to_datetime(field(raw,'FlightDate'),errors='raise').dt.strftime('%Y-%m-%d')
    f['Airline']=field(raw,'Reporting_Airline','ReportingAirline').astype(str)
    f['Origin']=field(raw,'Origin').astype(str); f['Destination']=field(raw,'Dest').astype(str)
    f['Route']=f.Origin+'–'+f.Destination; f['Month']=f.Date.str[:7]+'-01'
    f['FlightNumber']=field(raw,'Flight_Number_Reporting_Airline','FlightNum').astype(str)
    hh=pd.to_numeric(field(raw,'CRSDepTime'),errors='coerce')
    f['ScheduledHour']=(hh//100)%24; f['ScheduledDepartureHHMM']=hh
    f['DayOfWeek']=pd.to_datetime(f.Date).dt.dayofweek
    f['MonthOfYear']=pd.to_datetime(f.Date).dt.month
    f['DistanceMiles']=pd.to_numeric(field(raw,'Distance'),errors='coerce')
    f['IsCancelled']=pd.to_numeric(field(raw,'Cancelled'),errors='raise').astype(int)
    f['IsDiverted']=pd.to_numeric(field(raw,'Diverted'),errors='raise').astype(int)
    f['ArrivalDelayMin']=pd.to_numeric(field(raw,'ArrDelay'),errors='coerce')
    f['DepartureDelayMin']=pd.to_numeric(field(raw,'DepDelay'),errors='coerce')
    f['BlockMinutes']=pd.to_numeric(field(raw,'ActualElapsedTime'),errors='coerce')
    f['IsArrivalEligible']=((f.IsCancelled==0)&(f.IsDiverted==0)&f.ArrivalDelayMin.notna()).astype(int)
    f['IsDelayed']=np.where(f.IsArrivalEligible==1,(f.ArrivalDelayMin>=15).astype(int),np.nan)
    f.loc[f.IsArrivalEligible==0,'ArrivalDelayMin']=np.nan
    f['AircraftType']='Unknown'
    tail=field(raw,'Tail_Number','TailNum',required=False)
    f['Aircraft']=tail.map(lambda a: hashlib.sha256(str(a).encode()).hexdigest()[:12] if pd.notna(a) else 'Unknown')
    f['CancellationReason']=field(raw,'Cancellation_Code','CancellationCode',required=False).fillna('Not reported')
    f['FlightKey']=(f.Date+'|'+f.Airline+'|'+f.FlightNumber+'|'+f.Route+'|'+hh.astype(str)).map(lambda a: hashlib.sha256(a.encode()).hexdigest()[:20])
    if f.FlightKey.duplicated().any(): raise ValueError('Ambiguous flight identity; inspect duplicate composite records (not silently removed)')
    f['Evidence']='PUBLIC'
    causes=[]
    for col,cause in [('CarrierDelay','Carrier'),('WeatherDelay','Weather'),('NASDelay','NAS'),('SecurityDelay','Security'),('LateAircraftDelay','Late aircraft')]:
        vals=pd.to_numeric(field(raw,col,required=False),errors='coerce')
        ok=(f.IsArrivalEligible==1)&(f.ArrivalDelayMin>=15)&vals.notna()
        z=f.loc[ok,['FlightKey','Date','Month','Airline','Route','Origin','Destination','Evidence']].copy(); z['Cause']=cause; z['DelayMinutes']=vals[ok]; causes.append(z)
    return f,pd.concat(causes,ignore_index=True)
def normalize_traffic(raw):
    t=pd.DataFrame()
    t['Month']=pd.to_datetime(dict(year=field(raw,'Year','YEAR'),month=field(raw,'Month','MONTH'),day=1)).dt.strftime('%Y-%m-%d')
    t['Airline']=field(raw,'UniqueCarrier','UNIQUE_CARRIER','Carrier','CARRIER').astype(str)
    t['Origin']=field(raw,'Origin','ORIGIN').astype(str); t['Destination']=field(raw,'Dest','DEST').astype(str)
    t['Route']=t.Origin+'–'+t.Destination
    t['AircraftType']=field(raw,'AircraftType','AIRCRAFT_TYPE').astype(str)
    t['ServiceClass']=field(raw,'Class','CLASS').astype(str)
    for out,names in [('Passengers',('Passengers','PASSENGERS')),('Seats',('Seats','SEATS')),('Departures',('DepPerformed','DEPARTURES_PERFORMED')),('DistanceMiles',('Distance','DISTANCE')),('BlockMinutes',('RampTime','RAMP_TO_RAMP'))]:
        t[out]=pd.to_numeric(field(raw,*names),errors='raise')
    if t[['Month','Airline','Route','AircraftType','ServiceClass']].duplicated().any(): raise ValueError('Duplicate T-100 grain; scope/filter exports before importing')
    t['TrafficKey']=t[['Month','Airline','Route','AircraftType','ServiceClass']].astype(str).agg('|'.join,axis=1)
    t['SeatsPerDeparture']=np.divide(t.Seats,t.Departures,out=np.zeros(len(t)),where=t.Departures>0)
    t['RPM']=t.Passengers*t.DistanceMiles; t['ASM']=t.Seats*t.DistanceMiles
    t['Evidence']='PUBLIC'
    return t
