import numpy as np
import pandas as pd
from .common import *
from .scenario_engine import all_scenarios

ROUTES=[('JFK','LAX',2475),('JFK','ORD',740),('ATL','MIA',595),('ORD','DFW',801),('DFW','DEN',641),('SFO','SEA',679),('LAX','LAS',236),('ATL','JFK',760),('DEN','SEA',1024),('MIA','BOS',1258),('LAX','SFO',337),('ORD','ATL',606)]
AIRLINES=['Aurora Demo','Meridian Demo','Nimbus Demo','Pioneer Demo']
TYPES=['Narrowbody A','Narrowbody B','Regional','Widebody']
SEATS={'Narrowbody A':180,'Narrowbody B':154,'Regional':86,'Widebody':260}

def generate():
    rng=np.random.default_rng(CONFIG['seed']); days=pd.date_range(CONFIG['demo_start'],CONFIG['demo_end'])
    date=np.repeat(days,CONFIG['flights_per_day']); n=len(date)
    rlist=ROUTES+[(b,a,d) for a,b,d in ROUTES]; routeidx=rng.integers(0,len(rlist),n)
    aidx=rng.choice(len(AIRLINES),n,p=[.32,.28,.22,.18]); typeidx=rng.choice(4,n,p=[.42,.33,.18,.07])
    f=pd.DataFrame({'Date':date,'Airline':np.array(AIRLINES)[aidx],'Origin':[rlist[i][0] for i in routeidx],'Destination':[rlist[i][1] for i in routeidx],'DistanceMiles':[rlist[i][2] for i in routeidx],'AircraftType':np.array(TYPES)[typeidx]})
    f['Route']=f.Origin+'–'+f.Destination; f['Month']=f.Date.dt.to_period('M').dt.to_timestamp(); f['MonthOfYear']=f.Date.dt.month; f['DayOfWeek']=f.Date.dt.dayofweek
    f['ScheduledHour']=rng.choice(np.arange(5,24),n,p=np.array([1,3,6,8,8,7,6,6,6,6,6,7,8,8,6,5,3,2,1])/np.array([1,3,6,8,8,7,6,6,6,6,6,7,8,8,6,5,3,2,1]).sum())
    f['ScheduledDepartureHHMM']=f.ScheduledHour*100+rng.choice([0,5,10,15,20,25,30,35,40,45,50,55],n)
    f['FlightNumber']=np.arange(n)%9000+100; f['FlightKey']=['D%08d'%i for i in range(n)]
    f['Aircraft']=['D'+str(i)+'-'+str(j) for i,j in zip(aidx,rng.integers(1,31,n))]
    winter=f.MonthOfYear.isin([1,2,12]).to_numpy(); peak=f.MonthOfYear.isin([6,7,8,12]).to_numpy()
    late=(f.ScheduledHour>=16).to_numpy(); hub=f.Origin.isin(['JFK','ORD']).to_numpy()
    pcan=.012+.010*winter+.007*hub+.005*(aidx==2)
    f['IsCancelled']=(rng.random(n)<pcan).astype(int)
    f['IsDiverted']=((f.IsCancelled==0)&(rng.random(n)<.005)).astype(int)
    eligible=(f.IsCancelled==0)&(f.IsDiverted==0)
    f['IsArrivalEligible']=eligible.astype(int)
    logit=-2.0+.85*late+.45*hub+.50*winter+.25*peak+.28*(aidx==2)+.00013*f.DistanceMiles.to_numpy()
    delay_flag=rng.random(n)<1/(1+np.exp(-logit))
    delay=np.where(delay_flag,15+rng.gamma(2.0,16,n),np.minimum(14,rng.normal(-6,8,n)))
    f['ArrivalDelayMin']=np.where(eligible,delay.round(0),np.nan)
    f['IsDelayed']=np.where(eligible,(delay>=15).astype(int),np.nan)
    f['DepartureDelayMin']=np.where(f.IsCancelled==0,np.maximum(-20,delay+rng.normal(3,9,n)).round(),np.nan)
    f['BlockMinutes']=np.where(f.IsCancelled==0,(45+f.DistanceMiles/7.5+rng.normal(0,8,n)).clip(20).round(),np.nan)
    f['CancellationReason']=np.where(f.IsCancelled==1,rng.choice(['Carrier','Weather','NAS','Security'],n,p=[.36,.43,.20,.01]),'Not applicable')
    f['Evidence']='SIMULATED'; f['Date']=f.Date.dt.strftime('%Y-%m-%d'); f['Month']=f.Month.dt.strftime('%Y-%m-%d')
    # Cause minutes are only modelled for delayed eligible flights; split nonnegative signed arrival delay.
    d=f.loc[f.IsDelayed==1,['FlightKey','Date','Month','Airline','Route','Origin','Destination','ArrivalDelayMin','Evidence']].copy()
    c=[]
    shares=rng.dirichlet([2.8,1.2,1.6,.08,2.4],len(d))
    for i,cause in enumerate(['Carrier','Weather','NAS','Security','Late aircraft']):
        z=d.drop(columns='ArrivalDelayMin').copy(); z['Cause']=cause; z['DelayMinutes']=d.ArrivalDelayMin.to_numpy()*shares[:,i]; c.append(z)
    cause=pd.concat(c,ignore_index=True)
    # Separate synthetic monthly traffic, by departure/route/type (not passenger observations at flight grain).
    t=f.loc[f.IsCancelled==0].groupby(['Month','Airline','Route','Origin','Destination','AircraftType','DistanceMiles'],as_index=False).agg(Departures=('FlightKey','size'),BlockMinutes=('BlockMinutes','sum'))
    t['ServiceClass']='Scheduled passenger'; t['SeatsPerDeparture']=t.AircraftType.map(SEATS); t['Seats']=t.Departures*t.SeatsPerDeparture
    month=pd.to_datetime(t.Month).dt.month
    lf=np.clip(.78+.075*np.isin(month,[6,7,8,12])-.05*np.isin(month,[1,2])+rng.normal(0,.07,len(t)),.45,.99)
    t['Passengers']=np.rint(t.Seats*lf).astype(int); t['RPM']=t.Passengers*t.DistanceMiles; t['ASM']=t.Seats*t.DistanceMiles
    t['TrafficKey']=t[['Month','Airline','Route','AircraftType','ServiceClass']].astype(str).agg('|'.join,axis=1); t['Evidence']='SIMULATED'
    cust=f.loc[f.IsArrivalEligible==1,['Date','Month','Airline','Route','Origin','Destination','ArrivalDelayMin']].sample(n=min(8000,int(eligible.sum())),random_state=CONFIG['seed']).reset_index(drop=True)
    cust['ResponseKey']=['S%07d'%i for i in range(len(cust))]
    cust['Class']=rng.choice(['Economy','Premium','Business'],len(cust),p=[.75,.18,.07])
    for name in ['Comfort','Cleanliness','Service','Boarding']:
        cust[name]=np.clip(np.rint(rng.normal(3.8,.95,len(cust))-.005*cust.ArrivalDelayMin),1,5).astype(int)
    cust['Rating']=np.clip(np.rint(cust[['Comfort','Cleanliness','Service','Boarding']].mean(axis=1)+rng.normal(0,.6,len(cust))),1,5).astype(int)
    cust['Satisfied']=(cust.Rating>=4).astype(int); cust['Recommendation']=np.clip(np.rint(cust.Rating*2+rng.normal(0,1.4,len(cust))),0,10).astype(int)
    cust['Complaint']=(cust.Rating<=2).astype(int); cust['Evidence']='SIMULATED'
    return f,cause,t,cust
def dimensions(f,t,cust):
    start=min(f.Date.min(), t.Month.min(), cust.Date.min()); end=max(f.Date.max(),cust.Date.max(),(pd.Timestamp(t.Month.max())+pd.offsets.MonthEnd()).strftime('%Y-%m-%d'))
    dates=pd.date_range(start,end)
    d=pd.DataFrame({'Date':dates,'Month':dates.to_period('M').to_timestamp(),'Year':dates.year,'MonthNumber':dates.month,'MonthLabel':dates.strftime('%Y %b'),'Quarter':dates.quarter,'Weekday':dates.day_name(),'DayOfWeek':dates.dayofweek,'ISOWeek':dates.isocalendar().week.to_numpy(),'DateKey':dates.strftime('%Y%m%d').astype(int)})
    d['Date']=d.Date.dt.strftime('%Y-%m-%d'); d['Month']=d.Month.dt.strftime('%Y-%m-%d'); save(d,'DimDate')
    # Public national and demo monthly both have independent facts; their comparison must not imply common scope.
    months=pd.date_range(min(pd.Timestamp(start),pd.Timestamp('2022-01-01')),max(pd.Timestamp(end),pd.Timestamp('2026-06-01')),freq='MS')
    m=pd.DataFrame({'Month':months.strftime('%Y-%m-%d'),'Year':months.year,'MonthNumber':months.month,'MonthLabel':months.strftime('%Y %b'),'YearMonthSort':months.year*100+months.month})
    save(m,'DimMonth')
    save(pd.DataFrame({'Airline':sorted(set(f.Airline)|set(t.Airline))}),'DimAirline')
    airports=sorted(set(f.Origin)|set(f.Destination)|set(t.Origin)|set(t.Destination))
    save(pd.DataFrame({'Origin':airports}),'DimOriginAirport'); save(pd.DataFrame({'Destination':airports}),'DimDestinationAirport')
    routes=pd.concat([f[['Route','Origin','Destination','DistanceMiles']],t[['Route','Origin','Destination','DistanceMiles']]]).groupby(['Route','Origin','Destination'],as_index=False).DistanceMiles.median()
    save(routes,'DimRoute'); save(pd.DataFrame({'AircraftType':sorted(set(f.AircraftType)|set(t.AircraftType))}),'DimAircraftType')
    save(pd.DataFrame({'Aircraft':sorted(f.Aircraft.unique())}),'DimAircraft')
    save(pd.DataFrame({'Cause':['Carrier','Weather','NAS','Security','Late aircraft']}),'DimDelayCause')
    save(pd.DataFrame({'Scenario':['Baseline','Growth','Fuel stress']}),'DimScenario')
def build(f,c,t,cust,public_mode=False):
    dimensions(f,t,cust)
    save(f,'FactFlights'); save(c,'FactDelayCause'); save(t,'FactTraffic'); save(cust,'FactCustomer')
    # Even public-flight mode economics are explicitly scenarios, not source accounting.
    e=all_scenarios(t); save(e,'FactEconomics')
    fare=e.query("Scenario == 'Baseline'")[['EconomicsKey','Month','Airline','Route','Origin','Destination','AircraftType','FareUSD','ScenarioPassengers','Evidence']].rename(columns={'EconomicsKey':'FareKey'})
    save(fare,'FactFare')
    save(pd.read_csv(ROOT/'data/public/bts_passengers_monthly.csv'),'FactNationalPassenger')
