"""Produce documented TMDL-view script, M queries, DAX catalog and native visual layout blueprint.
No PBIX/PBIP is fabricated; desktop application and PBIR schema validation remain external.
"""
import sys,json,uuid,re
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.common import *
P=ROOT/'powerbi'
MEASURES={}
def m(name,expr,folder='Operations',fmt='#,##0'):
    MEASURES[name]={'expression':expr,'folder':folder,'format':fmt}
def measures():
    m('Scheduled Flights',"COUNTROWS(FactFlights)")
    m('Cancelled Flights',"CALCULATE([Scheduled Flights], FactFlights[IsCancelled] = 1)")
    m('Operated Flights',"[Scheduled Flights] - [Cancelled Flights]")
    m('Diverted Flights',"CALCULATE([Scheduled Flights], FactFlights[IsDiverted] = 1, FactFlights[IsCancelled] = 0)")
    m('Cancellation Rate',"DIVIDE([Cancelled Flights], [Scheduled Flights])",fmt='0.0%')
    m('Arrival Eligible Flights',"CALCULATE([Scheduled Flights], FactFlights[IsArrivalEligible] = 1)")
    m('On-Time Arrivals',"CALCULATE([Scheduled Flights], FactFlights[IsArrivalEligible] = 1, FactFlights[ArrivalDelayMin] < 15)")
    m('On-Time Performance %',"DIVIDE([On-Time Arrivals], [Arrival Eligible Flights])",fmt='0.0%')
    m('Delayed Flights',"CALCULATE([Scheduled Flights], FactFlights[IsArrivalEligible] = 1, FactFlights[ArrivalDelayMin] >= 15)")
    m('Delay Rate',"DIVIDE([Delayed Flights], [Arrival Eligible Flights])",fmt='0.0%')
    m('Mean Arrival Delay Min',"CALCULATE(AVERAGE(FactFlights[ArrivalDelayMin]), FactFlights[IsArrivalEligible] = 1)",fmt='0.0')
    m('Mean Positive Delay Min',"CALCULATE(AVERAGE(FactFlights[ArrivalDelayMin]), FactFlights[IsArrivalEligible] = 1, FactFlights[ArrivalDelayMin] >= 15)",fmt='0.0')
    m('Median Arrival Delay Min',"CALCULATE(MEDIAN(FactFlights[ArrivalDelayMin]), FactFlights[IsArrivalEligible] = 1)",fmt='0.0')
    m('Departure Eligible Flights',"CALCULATE([Scheduled Flights], FactFlights[IsCancelled] = 0, NOT ISBLANK(FactFlights[DepartureDelayMin]))")
    m('On-Time Departures',"CALCULATE([Scheduled Flights], FactFlights[IsCancelled] = 0, NOT ISBLANK(FactFlights[DepartureDelayMin]), FactFlights[DepartureDelayMin] < 15)")
    m('Departure OTP %',"DIVIDE([On-Time Departures], [Departure Eligible Flights])",fmt='0.0%')
    m('Non-Diverted Operated Flights',"[Operated Flights] - [Diverted Flights]")
    m('Delay Cause Minutes',"SUM(FactDelayCause[DelayMinutes])",'Disruptions','#,##0')
    m('Reported Cause Flights',"DISTINCTCOUNT(FactDelayCause[FlightKey])",'Disruptions')
    m('Cause Coverage %',"DIVIDE([Reported Cause Flights], [Delayed Flights])",'Disruptions','0.0%')
    for name,col in [('Passengers','Passengers'),('Available Seats','Seats'),('Traffic Departures','Departures'),('RPM','RPM'),('ASM','ASM')]: m(name,f'SUM(FactTraffic[{col}])','Traffic')
    m('Seat Load Factor %',"DIVIDE([Passengers],[Available Seats])",'Traffic','0.0%')
    m('Mileage Load Factor %',"DIVIDE([RPM],[ASM])",'Traffic','0.0%')
    m('Unused Seats',"[Available Seats]-[Passengers]",'Traffic')
    m('Traffic Rows',"COUNTROWS(FactTraffic)",'Traffic')
    m('Block Hours',"DIVIDE(SUM(FactTraffic[BlockMinutes]),60)",'Fleet','#,##0.0')
    m('Block Hours per Departure',"DIVIDE([Block Hours],[Traffic Departures])",'Fleet','0.00')
    m('Observed Aircraft',"CALCULATE(DISTINCTCOUNT(FactFlights[Aircraft]),FactFlights[Aircraft] <> \"Unknown\",FactFlights[IsCancelled] = 0)",'Fleet')
    m('Aircraft Types',"CALCULATE(DISTINCTCOUNT(FactTraffic[AircraftType]),FactTraffic[AircraftType] <> \"Unknown\")",'Fleet')
    m('Aircraft Days',"COUNTROWS(SUMMARIZE(FILTER(FactFlights,FactFlights[Aircraft] <> \"Unknown\" && FactFlights[IsCancelled] = 0),FactFlights[Aircraft],FactFlights[Date]))",'Fleet')
    m('Flight Block Hours',"DIVIDE(CALCULATE(SUM(FactFlights[BlockMinutes]),FactFlights[IsCancelled] = 0),60)",'Fleet','#,##0.0')
    m('Hours per Observed Aircraft-Day',"DIVIDE(CALCULATE([Flight Block Hours],FactFlights[Aircraft] <> \"Unknown\"),[Aircraft Days])",'Fleet','0.00')
    # Always choose exactly one scenario; default baseline when no single selection.
    for name,col,folder,fmt in [
      ('Simulated Revenue','RevenueUSD','Economics (SIMULATED)','$#,##0'),('Simulated Operating Cost','OperatingCostUSD','Economics (SIMULATED)','$#,##0'),
      ('Simulated Fuel Cost','FuelUSD','Fuel (SIMULATED)','$#,##0'),('Simulated Fixed Cost','FixedUSD','Economics (SIMULATED)','$#,##0'),
      ('Simulated Variable Cost','VariableUSD','Economics (SIMULATED)','$#,##0'),('Simulated Fuel Gallons','FuelGallons','Fuel (SIMULATED)','#,##0'),
      ('Simulated CO2 Kg','CO2Kg','Fuel (SIMULATED)','#,##0'),('Scenario Seats','ScenarioSeats','Scenario','#,##0'),('Scenario Passengers','ScenarioPassengers','Scenario','#,##0'),('Scenario RPM','ScenarioRPM','Scenario','#,##0'),('Scenario ASM','ScenarioASM','Scenario','#,##0')]:
        m(name,f'VAR S = SELECTEDVALUE(DimScenario[Scenario], "Baseline") RETURN CALCULATE(SUM(FactEconomics[{col}]), REMOVEFILTERS(DimScenario), FactEconomics[Scenario] = S)',folder,fmt)
    m('Simulated Operating Profit',"[Simulated Revenue]-[Simulated Operating Cost]",'Economics (SIMULATED)','$#,##0;($#,##0)')
    m('Simulated Operating Margin %',"DIVIDE([Simulated Operating Profit],[Simulated Revenue])",'Economics (SIMULATED)','0.0%')
    m('Scenario Load Factor %',"DIVIDE([Scenario Passengers],[Scenario Seats])",'Scenario','0.0%')
    m('Simulated Weighted Fare USD',"DIVIDE([Simulated Revenue],[Scenario Passengers])",'Pricing (SIMULATED)','$#,##0.00')
    m('Simulated Break-even Load Factor %','VAR S = SELECTEDVALUE(DimScenario[Scenario], "Baseline") VAR D = CALCULATE(SUMX(FactEconomics,FactEconomics[ScenarioSeats]*(FactEconomics[FareUSD]-28)),REMOVEFILTERS(DimScenario),FactEconomics[Scenario] = S) RETURN IF(D>0,DIVIDE([Simulated Fuel Cost]+[Simulated Fixed Cost],D))','Economics (SIMULATED)','0.0%')
    m('Simulated Fuel Gallons per 1000 RPM','DIVIDE([Simulated Fuel Gallons]*1000,[Scenario RPM])','Fuel (SIMULATED)','0.00')
    m('Estimated CO2 Tonnes','DIVIDE([Simulated CO2 Kg],1000)','Fuel (SIMULATED)','#,##0.00')
    m('Simulated Fare Observations','COUNTROWS(FactFare)','Pricing (SIMULATED)')
    m('Baseline Weighted Fare USD','DIVIDE(SUMX(FactFare,FactFare[FareUSD]*FactFare[ScenarioPassengers]),SUM(FactFare[ScenarioPassengers]))','Pricing (SIMULATED)','$#,##0.00')
    m('Simulated Passenger Yield USD per RPM','DIVIDE([Simulated Revenue],[Scenario RPM])','Pricing (SIMULATED)','$0.000')
    m('Survey Responses','COUNTROWS(FactCustomer)','Customer (SIMULATED)')
    m('Satisfied Responses','SUM(FactCustomer[Satisfied])','Customer (SIMULATED)')
    m('Satisfaction Rate','DIVIDE([Satisfied Responses],[Survey Responses])','Customer (SIMULATED)','0.0%')
    m('Mean Rating','AVERAGE(FactCustomer[Rating])','Customer (SIMULATED)','0.00')
    m('Complaints','SUM(FactCustomer[Complaint])','Customer (SIMULATED)')
    m('Promoters','CALCULATE([Survey Responses],FactCustomer[Recommendation]>=9)','Customer (SIMULATED)')
    m('Detractors','CALCULATE([Survey Responses],FactCustomer[Recommendation]<=6)','Customer (SIMULATED)')
    m('Simulated NPS','100*DIVIDE([Promoters]-[Detractors],[Survey Responses])','Customer (SIMULATED)','0.0')
    for val in ['Comfort','Cleanliness','Service','Boarding']: m('Mean '+val,f'AVERAGE(FactCustomer[{val}])','Customer (SIMULATED)','0.00')
    m('Scored Test Flights','COUNTROWS(FactDelayRisk)','Forecast')
    m('High Risk Flights','SUM(FactDelayRisk[HighRisk])','Forecast')
    m('Mean Delay Probability','AVERAGE(FactDelayRisk[Probability])','Forecast','0.0%')
    m('True Positive','CALCULATE([Scored Test Flights],FactDelayRisk[HighRisk]=1,FactDelayRisk[IsDelayed]=1)','Forecast')
    m('False Positive','CALCULATE([Scored Test Flights],FactDelayRisk[HighRisk]=1,FactDelayRisk[IsDelayed]=0)','Forecast')
    m('False Negative','CALCULATE([Scored Test Flights],FactDelayRisk[HighRisk]=0,FactDelayRisk[IsDelayed]=1)','Forecast')
    m('True Negative','CALCULATE([Scored Test Flights],FactDelayRisk[HighRisk]=0,FactDelayRisk[IsDelayed]=0)','Forecast')
    m('Test Precision','DIVIDE([True Positive],[True Positive]+[False Positive])','Forecast','0.0%')
    m('Test Recall','DIVIDE([True Positive],[True Positive]+[False Negative])','Forecast','0.0%')
    m('Test F1','DIVIDE(2*[Test Precision]*[Test Recall],[Test Precision]+[Test Recall])','Forecast','0.0%')
    m('Public National Passengers Millions','SUM(FactNationalPassenger[PassengersMillions])','Public National','#,##0.0')
    m('National Actual Millions','CALCULATE(SUM(FactDemandForecast[ActualMillions]),FactDemandForecast[Series]="Actual")','Public National','#,##0.0')
    m('National Forecast Millions','CALCULATE(SUM(FactDemandForecast[PredictedMillions]),FactDemandForecast[Series]="Forecast")','Public National','#,##0.0')
    m('National Forecast Lower Millions','CALCULATE(SUM(FactDemandForecast[LowerMillions]),FactDemandForecast[Series]="Forecast")','Public National','#,##0.0')
    m('National Forecast Upper Millions','CALCULATE(SUM(FactDemandForecast[UpperMillions]),FactDemandForecast[Series]="Forecast")','Public National','#,##0.0')
    m('National Backtest Prediction','CALCULATE(SUM(FactDemandForecast[PredictedMillions]),FactDemandForecast[Series]="Backtest")','Public National','#,##0.0')
    m('National Backtest MAE','AVERAGEX(FILTER(FactDemandForecast,FactDemandForecast[Series]="Backtest"),ABS(FactDemandForecast[ActualMillions]-FactDemandForecast[PredictedMillions]))','Public National','0.00')
    m('National Backtest WAPE','VAR T=FILTER(FactDemandForecast,FactDemandForecast[Series]="Backtest") RETURN DIVIDE(SUMX(T,ABS(FactDemandForecast[ActualMillions]-FactDemandForecast[PredictedMillions])),SUMX(T,FactDemandForecast[ActualMillions]))','Public National','0.0%')
    m('National Backtest Interval Coverage','VAR T=FILTER(FactDemandForecast,FactDemandForecast[Series]="Backtest") RETURN DIVIDE(COUNTROWS(FILTER(T,FactDemandForecast[ActualMillions]>=FactDemandForecast[LowerMillions] && FactDemandForecast[ActualMillions]<=FactDemandForecast[UpperMillions])),COUNTROWS(T))','Public National','0.0%')
    m('Passenger Prior Year','VAR Shifted = SELECTCOLUMNS(VALUES(DimMonth[Month]),"Prior",EDATE(DimMonth[Month],-12)) RETURN CALCULATE([Passengers],REMOVEFILTERS(DimMonth),TREATAS(Shifted,DimMonth[Month]))','Time intelligence')
    m('Passenger YoY %','VAR P=[Passenger Prior Year] RETURN IF(NOT ISBLANK(P),DIVIDE([Passengers]-P,P))','Time intelligence','0.0%')
    m('Passenger Rolling 12M','VAR EndMonth=MAX(DimMonth[Month]) RETURN CALCULATE([Passengers],FILTER(ALL(DimMonth),DimMonth[Month]>EDATE(EndMonth,-12) && DimMonth[Month]<=EndMonth))','Time intelligence')
    m('Flight Prior Year','VAR Shifted=SELECTCOLUMNS(VALUES(DimMonth[Month]),"Prior",EDATE(DimMonth[Month],-12)) RETURN CALCULATE([Scheduled Flights],REMOVEFILTERS(DimMonth),TREATAS(Shifted,DimMonth[Month]))','Time intelligence')
    m('Flight YoY %','VAR P=[Flight Prior Year] RETURN IF(NOT ISBLANK(P),DIVIDE([Scheduled Flights]-P,P))','Time intelligence','0.0%')
    m('Route Passenger Rank','RANKX(ALLSELECTED(DimRoute[Route]),[Passengers],,DESC,DENSE)','Traffic')
    m('Route Profit Rank','RANKX(ALLSELECTED(DimRoute[Route]),[Simulated Operating Profit],,DESC,DENSE)','Economics (SIMULATED)')
    m('Observed National Months','DISTINCTCOUNT(FactNationalPassenger[Month])','QA')
    m('Delay Outcome Missing','CALCULATE([Scheduled Flights],FactFlights[IsCancelled]=0,FactFlights[IsDiverted]=0,ISBLANK(FactFlights[ArrivalDelayMin]))','QA')
    m('Scenario Baseline Revenue','CALCULATE(SUM(FactEconomics[RevenueUSD]),REMOVEFILTERS(DimScenario),FactEconomics[Scenario]="Baseline")','Scenario','$#,##0')
    m('Scenario Revenue Delta','[Simulated Revenue]-[Scenario Baseline Revenue]','Scenario','$#,##0')
    m('Scenario Baseline Fuel Cost','CALCULATE(SUM(FactEconomics[FuelUSD]),REMOVEFILTERS(DimScenario),FactEconomics[Scenario]="Baseline")','Scenario','$#,##0')
    m('Scenario Fuel Cost Delta','[Simulated Fuel Cost]-[Scenario Baseline Fuel Cost]','Scenario','$#,##0')
measures()

def get_types(p):
    df=pd.read_csv(p); schema={}
    for c in df:
        if c in ('Date','Month','ForecastOrigin'): schema[c]=('dateTime','type date')
        elif pd.api.types.is_integer_dtype(df[c]): schema[c]=('int64','Int64.Type')
        elif pd.api.types.is_numeric_dtype(df[c]): schema[c]=('double','type number')
        else: schema[c]=('string','type text')
    return schema
tables={p.stem:get_types(p) for p in sorted(CUR.glob('*.csv'))}
relationships=[]
def rel(f,col,d,dcol=None):
    if col in tables[f] and (dcol or col) in tables[d]:
        relationships.append({'fact':f,'foreign_key':col,'dimension':d,'primary_key':dcol or col,'cardinality':'many-to-one','direction':'single'})
for fact in [x for x in tables if x.startswith('Fact')]:
    if 'Date' in tables[fact]: rel(fact,'Date','DimDate')
    if 'Month' in tables[fact]: rel(fact,'Month','DimMonth')
    for col,dim in [('Airline','DimAirline'),('Route','DimRoute'),('Origin','DimOriginAirport'),('Destination','DimDestinationAirport'),('AircraftType','DimAircraftType'),('Aircraft','DimAircraft'),('Cause','DimDelayCause'),('Scenario','DimScenario')]:
        if col in tables[fact]:
            # Avoid orphan relationship in user-supplied public operational mode, e.g. unlinked survey.
            a=pd.read_csv(path(fact),usecols=[col]); b=pd.read_csv(path(dim),usecols=[col])
            if a[col].isin(b[col]).all(): rel(fact,col,dim)
# Model script targeted to empty Desktop model. Root is an editable shared M expression.
script=['createOrReplace','', '\texpression RootFolder = "C:\\AeroMetrics\\data\\curated" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]','']
for tab,cols in tables.items():
    types=', '.join('{"'+c+'", '+mt+'}' for c,(dt,mt) in cols.items())
    query=f'''let
    Source = Csv.Document(File.Contents(RootFolder & "\\{tab}.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{{types}}}, "en-US")
in
    Typed'''
    (P/'powerquery'/f'{tab}.pq').write_text(query+'\n')
    script.append('\ttable '+tab)
    if tab=='FactFlights':
        for name,v in MEASURES.items():
            script.extend(["\t\tmeasure '"+name.replace("'","''")+"' = "+v['expression'], '\t\t\tformatString: '+v['format'],'\t\t\tdisplayFolder: '+v['folder'],''])
    for c,(dt,mt) in cols.items():
        script.extend([f"\t\tcolumn {c}",f'\t\t\tdataType: {dt}', '\t\t\tsummarizeBy: none',f'\t\t\tsourceColumn: {c}'])
        if dt=='dateTime': script.append('\t\t\tformatString: yyyy-MM-dd')
        # All imported columns are explicit. MonthLabel sorted by unique year-month key for DimMonth.
        if tab=='DimMonth' and c=='MonthLabel': script.append('\t\t\tsortByColumn: YearMonthSort')
        script.append('')
    script.extend([f'\t\tpartition {tab} = m','\t\t\tmode: import','\t\t\tsource =']+['\t\t\t\t'+l for l in query.splitlines()]+[''])
for r in relationships:
    rid=uuid.uuid5(uuid.NAMESPACE_URL, r['fact']+r['foreign_key']+r['dimension'])
    script.extend([f'\trelationship {rid}',f"\t\tfromColumn: {r['fact']}.{r['foreign_key']}",f"\t\ttoColumn: {r['dimension']}.{r['primary_key']}",''])
(P/'AeroMetrics_Model.tmdl').write_text('\n'.join(script).rstrip()+'\n')
(P/'powerquery/RootFolder.pq').write_text('"C:\\AeroMetrics\\data\\curated" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]\n')
write_json(P/'model-spec.json',{'scope':'TMDL script for import into a blank Desktop project; not engine-validated','tables':tables,'relationships':relationships,'measure_home':'FactFlights','measures':MEASURES,'date_scope':'Month slicer filters all month-keyed facts. Day slicer only affects daily facts. No fact-to-fact links.'})
(P/'dax'/'measures.dax').write_text('// Reference catalog; use TMDL apply or create individual measures.\n\n'+'\n\n'.join(f'{k} = {v["expression"]}' for k,v in MEASURES.items())+'\n')
(P/'dax'/'validation-query.dax').write_text('EVALUATE ROW("Scheduled", [Scheduled Flights], "Cancelled", [Cancelled Flights], "Eligible", [Arrival Eligible Flights], "OnTime", [On-Time Arrivals], "Passengers", [Passengers], "Seats", [Available Seats], "LoadFactor", [Seat Load Factor %], "PublicMonths", [Observed National Months])\n')
# Fields are qualified; measures all reside in FactFlights; page-specific structured visual blueprint.
def v(kind,title,axis,values):
    return {'kind':kind,'title':title,'axis':axis,'values':values}
def pg(name,scope,kpis,visuals):return {'name':name,'evidence':scope,'kpis':kpis,'visuals':visuals}
ops='SIMULATED operational demonstration; replace with verified BTS exports for public operational analysis'
sim='SIMULATED — illustrative, not actual airline accounts or observations'
pages=[
pg('Executive & Airline Performance',ops,['Scheduled Flights','On-Time Performance %','Cancellation Rate','Mean Positive Delay Min','Passengers','Seat Load Factor %'],[
v('line','Scheduled flights by month','DimMonth.Month',['Scheduled Flights']),v('bar','Airline punctuality (%)','DimAirline.Airline',['On-Time Performance %']),v('bar','Routes by flights','DimRoute.Route',['Scheduled Flights']),v('line','On-time trend (%)','DimMonth.Month',['On-Time Performance %']),v('matrix','Airline performance','DimAirline.Airline',['Scheduled Flights','On-Time Performance %','Cancellation Rate']),v('bar','Delay by route (minutes)','DimRoute.Route',['Mean Positive Delay Min']) ]),
pg('Passenger Traffic Intelligence',ops,['Passengers','Available Seats','Seat Load Factor %','Mileage Load Factor %','Traffic Departures','Passenger YoY %'],[
v('line','Passengers and seats by month','DimMonth.Month',['Passengers','Available Seats']),v('bar','Passengers by airline','DimAirline.Airline',['Passengers']),v('bar','Passengers by route','DimRoute.Route',['Passengers']),v('line','Seat load factor (%)','DimMonth.Month',['Seat Load Factor %']),v('matrix','Route load factor and capacity','DimRoute.Route',['Passengers','Available Seats','Seat Load Factor %']),v('bar','Passenger YoY by airline (%)','DimAirline.Airline',['Passenger YoY %'])]),
pg('Airport Operations',ops,['Operated Flights','Non-Diverted Operated Flights','Departure OTP %','On-Time Performance %','Median Arrival Delay Min','Diverted Flights'],[
v('bar','Operated departures by origin','DimOriginAirport.Origin',['Operated Flights']),v('bar','Non-diverted operated arrivals by destination','DimDestinationAirport.Destination',['Non-Diverted Operated Flights']),v('column','Scheduled flights by local departure hour','FactFlights.ScheduledHour',['Scheduled Flights']),v('line','Departure OTP by month (%)','DimMonth.Month',['Departure OTP %']),v('matrix','Origin airport performance','DimOriginAirport.Origin',['Scheduled Flights','Departure OTP %','Mean Arrival Delay Min']),v('bar','Arrival OTP by destination (%)','DimDestinationAirport.Destination',['On-Time Performance %'])]),
pg('Flight Delay Intelligence',ops,['Delay Rate','Mean Arrival Delay Min','Mean Positive Delay Min','Delay Cause Minutes','High Risk Flights','Cause Coverage %'],[
v('bar','Reported/demo cause minutes','DimDelayCause.Cause',['Delay Cause Minutes']),v('column','Delay rate by scheduled hour (%)','FactFlights.ScheduledHour',['Delay Rate']),v('bar','Positive delay by route (min)','DimRoute.Route',['Mean Positive Delay Min']),v('line','Delay rate by month (%)','DimMonth.Month',['Delay Rate']),v('matrix','Held-out route risk','DimRoute.Route',['Scored Test Flights','High Risk Flights','Mean Delay Probability']),v('bar','Mean delay probability by airline (%)','DimAirline.Airline',['Mean Delay Probability'])]),
pg('Cancellation & Disruption',ops,['Cancelled Flights','Cancellation Rate','Diverted Flights','Operated Flights','Scheduled Flights','Non-Diverted Operated Flights'],[
v('line','Cancellation rate by month (%)','DimMonth.Month',['Cancellation Rate']),v('bar','Cancellation count by reason','FactFlights.CancellationReason',['Cancelled Flights']),v('bar','Cancellations by origin','DimOriginAirport.Origin',['Cancelled Flights']),v('column','Cancellation rate by departure hour (%)','FactFlights.ScheduledHour',['Cancellation Rate']),v('matrix','Airline cancellations','DimAirline.Airline',['Scheduled Flights','Cancelled Flights','Cancellation Rate']),v('bar','Diversions by route','DimRoute.Route',['Diverted Flights'])]),
pg('Route Profitability',sim,['Simulated Revenue','Simulated Operating Cost','Simulated Operating Profit','Simulated Operating Margin %','Simulated Break-even Load Factor %','Scenario Load Factor %'],[
v('bar','Simulated route revenue (USD)','DimRoute.Route',['Simulated Revenue']),v('line','Simulated revenue & cost (USD)','DimMonth.Month',['Simulated Revenue','Simulated Operating Cost']),v('bar','Simulated operating margin (%)','DimRoute.Route',['Simulated Operating Margin %']),v('column','Cost components (USD)','DimAirline.Airline',['Simulated Fuel Cost','Simulated Fixed Cost','Simulated Variable Cost']),v('matrix','Route scenario economics','DimRoute.Route',['Simulated Revenue','Simulated Operating Profit','Simulated Break-even Load Factor %']),v('bar','Break-even vs scenario load factor (%)','DimRoute.Route',['Simulated Break-even Load Factor %','Scenario Load Factor %'])]),
pg('Fleet Utilization',ops,['Observed Aircraft','Traffic Departures','Block Hours','Block Hours per Departure','Aircraft Types','Hours per Observed Aircraft-Day'],[
v('bar','Departures by aircraft type','DimAircraftType.AircraftType',['Traffic Departures']),v('line','Reported/demo block hours','DimMonth.Month',['Block Hours']),v('bar','Hours per departure by aircraft type','DimAircraftType.AircraftType',['Block Hours per Departure']),v('matrix','Fleet activity by type','DimAircraftType.AircraftType',['Traffic Departures','Block Hours','Block Hours per Departure']),v('bar','Block hours by route','DimRoute.Route',['Block Hours']),v('bar','Observed aircraft by airline','DimAirline.Airline',['Observed Aircraft'])]),
pg('Fuel & Sustainability',sim,['Simulated Fuel Gallons','Simulated Fuel Cost','Simulated Fuel Gallons per 1000 RPM','Estimated CO2 Tonnes','Scenario Fuel Cost Delta','Scenario Passengers'],[
v('line','Simulated fuel gallons over time','DimMonth.Month',['Simulated Fuel Gallons']),v('bar','Simulated fuel by route (gal)','DimRoute.Route',['Simulated Fuel Gallons']),v('column','Estimated CO2 by scenario operator (t)','DimAirline.Airline',['Estimated CO2 Tonnes']),v('line','Simulated fuel spend (USD)','DimMonth.Month',['Simulated Fuel Cost']),v('matrix','Fuel intensity by type','DimAircraftType.AircraftType',['Simulated Fuel Gallons','Simulated Fuel Gallons per 1000 RPM','Estimated CO2 Tonnes']),v('bar','Scenario fuel spend delta (USD)','DimRoute.Route',['Scenario Fuel Cost Delta'])]),
pg('Ticket Pricing & Revenue',sim,['Baseline Weighted Fare USD','Simulated Weighted Fare USD','Simulated Revenue','Simulated Passenger Yield USD per RPM','Scenario Revenue Delta','Simulated Fare Observations'],[
v('line','Simulated weighted fare (USD)','DimMonth.Month',['Simulated Weighted Fare USD']),v('bar','Simulated route fare (USD)','DimRoute.Route',['Simulated Weighted Fare USD']),v('line','Simulated revenue trend (USD)','DimMonth.Month',['Simulated Revenue']),v('bar','Simulated passenger yield (USD/RPM)','DimRoute.Route',['Simulated Passenger Yield USD per RPM']),v('matrix','Pricing scenario by route','DimRoute.Route',['Baseline Weighted Fare USD','Simulated Weighted Fare USD','Scenario Revenue Delta']),v('bar','Revenue variance vs baseline (USD)','DimAirline.Airline',['Scenario Revenue Delta'])]),
pg('Customer Experience',sim,['Survey Responses','Mean Rating','Satisfaction Rate','Simulated NPS','Complaints','Satisfied Responses'],[
v('column','Survey rating distribution','FactCustomer.Rating',['Survey Responses']),v('bar','Service attributes (1–5)','FactCustomer.Class',['Mean Comfort','Mean Cleanliness','Mean Service','Mean Boarding']),v('bar','Satisfaction by class (%)','FactCustomer.Class',['Satisfaction Rate']),v('line','Satisfaction trend (%)','DimMonth.Month',['Satisfaction Rate']),v('matrix','Survey sample and satisfaction','FactCustomer.Class',['Survey Responses','Mean Rating','Satisfaction Rate']),v('bar','Recommendation by class (NPS)','FactCustomer.Class',['Simulated NPS'])]),
pg('Seasonal Demand','PUBLIC national series, US scheduled airlines domestic + international; demo route capacity is separate',['Public National Passengers Millions','Observed National Months','Passengers','Passenger YoY %','Passenger Rolling 12M','Seat Load Factor %'],[
v('line','Public national passengers (millions)','DimMonth.Month',['Public National Passengers Millions']),v('column','National seasonality (millions across selected years)','DimMonth.MonthNumber',['Public National Passengers Millions']),v('line','Demo passengers vs seats','DimMonth.Month',['Passengers','Available Seats']),v('line','Demo rolling 12M passengers','DimMonth.Month',['Passenger Rolling 12M']),v('matrix','Demo route capacity','DimRoute.Route',['Passengers','Available Seats','Unused Seats']),v('bar','Demo load factor by route (%)','DimRoute.Route',['Seat Load Factor %'])]),
pg('Predictive Intelligence & Strategy','PUBLIC national forecast vintage Dec 2025; SIMULATED held-out delay model, not live predictions',['National Forecast Millions','National Backtest MAE','National Backtest WAPE','National Backtest Interval Coverage','Test Precision','Test Recall'],[
v('line','National actual and forecast (millions)','DimMonth.Month',['National Actual Millions','National Forecast Millions','National Forecast Lower Millions','National Forecast Upper Millions']),v('line','National 2025 holdout (millions)','DimMonth.Month',['National Actual Millions','National Backtest Prediction']),v('bar','Held-out delay risk by route (%)','DimRoute.Route',['Mean Delay Probability']),v('column','Reliability bins — isolated static model evaluation','DelayCalibration.Band',['Mean Delay Probability']),v('matrix','Delay model held-out test','DimAirline.Airline',['True Positive','False Positive','True Negative','False Negative']),v('bar','Scenario route profit (USD; simulated)','DimRoute.Route',['Simulated Operating Profit'])])
]
# Reliability uses its static data table column; explicit aggregation blueprint rather than unrelated fact measure.
for x in pages[-1]['visuals']:
    if x['axis']=='DelayCalibration.Band':
        x['values']=[]; x['columns']=['DelayCalibration.MeanPrediction','DelayCalibration.ObservedRate']; x['aggregation']='Average'; x['title']='Static reliability bins (prediction vs observed fraction)'
for i,p in enumerate(pages):
    p['page_id']=f'page_{i+1:02d}'; p['canvas']={'width':1600,'height':900}
    p['navigation']={'x':0,'y':0,'width':218,'height':900,'type':'Native page navigator'}
    p['header']={'x':238,'y':18,'width':1342,'height':62}
    p['filters']=[{'field':x,'x':238+j*263,'y':89,'width':250,'height':52} for j,x in enumerate(['DimMonth.MonthLabel','DimAirline.Airline','DimRoute.Route','DimOriginAirport.Origin','DimScenario.Scenario'])]
    # Scenario and airline/route filters do not affect independent public national facts; label clearly.
    p['cards']=[{'measure':k,'x':238+j*223,'y':157,'width':215,'height':100} for j,k in enumerate(p['kpis'])]
    for j,x in enumerate(p['visuals']):
        x.update({'x':238+(j%3)*449,'y':274+(j//3)*290,'width':437,'height':276})
    p['footer']={'x':238,'y':864,'width':1340,'height':26,'text':'AeroMetrics | evidence class shown per page | 2022–25 public national; 2023–25 demo'}
write_json(P/'report-layout.json',{'status':'Native Power BI visual blueprint; not a PBIR report definition or rendered report','pages':pages})
theme={'name':'AeroMetrics Midnight','dataColors':['#22D3EE','#3B82F6','#2DD4BF','#FBBF24','#FB7185','#A78BFA','#94A3B8'],'background':'#071525','foreground':'#F1F5F9','tableAccent':'#22D3EE','good':'#2DD4BF','neutral':'#FBBF24','bad':'#FB7185','maximum':'#22D3EE','center':'#3B82F6','minimum':'#10243A','textClasses':{'title':{'fontFace':'Segoe UI Semibold','fontSize':16,'color':'#F1F5F9'},'label':{'fontFace':'Segoe UI','fontSize':12,'color':'#9DB1C4'},'callout':{'fontFace':'Segoe UI Semibold','fontSize':28,'color':'#F1F5F9'},'header':{'fontFace':'Segoe UI Semibold','fontSize':14,'color':'#F1F5F9'}}}
write_json(P/'theme/aerometrics-theme.json',theme)
print(f'Power BI authoring kit: {len(tables)} tables, {len(relationships)} single-direction relationships, {len(MEASURES)} DAX measures, {len(pages)} layout pages.')
