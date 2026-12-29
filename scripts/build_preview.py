"""Create self-contained offline HTML preview, distinct from actual Power BI."""
from pathlib import Path
import json,sys
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.common import CUR,CONFIG,MODELS
cols={
'f':['FlightKey','Month','Date','Airline','Route','Origin','Destination','Aircraft','AircraftType','ScheduledHour','DayOfWeek','IsCancelled','IsDiverted','IsArrivalEligible','IsDelayed','ArrivalDelayMin','DepartureDelayMin','BlockMinutes','CancellationReason'],
't':['Month','Airline','Route','Origin','Destination','AircraftType','DistanceMiles','Passengers','Seats','Departures','BlockMinutes','RPM','ASM','SeatsPerDeparture'],
'c':['Month','Airline','Route','Cause','DelayMinutes'],
'e':['Month','Airline','Route','AircraftType','Scenario','ScenarioSeats','ScenarioPassengers','ScenarioRPM','RevenueUSD','OperatingCostUSD','ProfitUSD','FuelGallons','FuelUSD','FixedUSD','VariableUSD','FareUSD','CO2Kg','BreakEvenLF'],
's':['Month','Airline','Route','Class','Rating','Satisfied','Complaint','Recommendation','Comfort','Cleanliness','Service','Boarding'],
'r':['Month','Airline','Route','Probability','IsDelayed','FlightKey'],
'n':['Month','PassengersMillions'],
'p':['Month','Series','ActualMillions','PredictedMillions','LowerMillions','UpperMillions']
}
names=dict(f='FactFlights',t='FactTraffic',c='FactDelayCause',e='FactEconomics',s='FactCustomer',r='FactDelayRisk',n='FactNationalPassenger',p='FactDemandForecast')
bundle={}
for k,name in names.items():
    df=pd.read_csv(CUR/(name+'.csv'),usecols=cols[k])[cols[k]]
    bundle[k]={'columns':cols[k],'rows':json.loads(df.to_json(orient='values',double_precision=5))}
bundle['model']={x:json.loads((MODELS/'metrics'/f'{x}.json').read_text()) for x in ['delay','demand']}
bundle['evidence']=pd.read_csv(CUR/'FactFlights.csv',usecols=['Evidence']).Evidence.iloc[0]
bundle['config']=CONFIG
template=(ROOT/'preview/index.template.html').read_text()
out=template.replace('/*STYLE*/',(ROOT/'preview/style.css').read_text()).replace('/*DATA*/',json.dumps(bundle,separators=(',',':'),ensure_ascii=False)).replace('/*SCRIPT*/',(ROOT/'preview/app.js').read_text())
(ROOT/'preview/AeroMetrics-demo.html').write_text(out)
print(f'Offline portfolio demo: {len(out):,} characters.')
