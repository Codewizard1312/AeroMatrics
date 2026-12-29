import numpy as np
import pandas as pd
from .common import CONFIG

def economics(traffic,scenario='Baseline',fare_change=0.,fuel_change=0.,capacity_change=0.):
    """Illustrative independent route-month scenarios; traffic is not actual airline accounting."""
    if min(fare_change,fuel_change,capacity_change)<-1: raise ValueError('Invalid change')
    cfg=CONFIG['scenario']; x=traffic.copy()
    x['Scenario']=scenario
    x['CapacityChange']=capacity_change; x['FareChange']=fare_change; x['FuelPriceChange']=fuel_change
    x['ScenarioSeats']=np.rint(x.Seats*(1+capacity_change)).astype(int)
    lf=np.divide(x.Passengers,x.Seats,out=np.zeros(len(x)),where=x.Seats>0).clip(0,1)
    x['ScenarioPassengers']=np.rint(x.ScenarioSeats*lf).astype(int)
    x['ScenarioRPM']=x.ScenarioPassengers*x.DistanceMiles
    x['ScenarioASM']=x.ScenarioSeats*x.DistanceMiles
    x['FareUSD']=(62+0.115*x.DistanceMiles)*(1+fare_change)
    x['FuelGallons']=x.Departures*x.DistanceMiles*(0.84+0.0006*x.SeatsPerDeparture)*(1+capacity_change)
    x['FuelUSD']=x.FuelGallons*cfg['fuel_usd_per_gallon']*(1+fuel_change)
    x['FixedUSD']=x.Departures*cfg['fixed_cost_per_departure']
    x['VariableUSD']=x.ScenarioPassengers*cfg['variable_passenger_cost']
    x['RevenueUSD']=x.ScenarioPassengers*x.FareUSD
    x['OperatingCostUSD']=x.FuelUSD+x.FixedUSD+x.VariableUSD
    x['ProfitUSD']=x.RevenueUSD-x.OperatingCostUSD
    x['CO2Kg']=x.FuelGallons*cfg['co2_kg_per_gallon']
    den=x.ScenarioSeats*(x.FareUSD-cfg['variable_passenger_cost'])
    x['BreakEvenLF']=np.divide(x.FuelUSD+x.FixedUSD,den,out=np.full(len(x),np.nan),where=den>0)
    x['Evidence']='SIMULATED'; x['EconomicsKey']=x.TrafficKey+'|'+scenario
    cols=['EconomicsKey','Month','Airline','Route','Origin','Destination','AircraftType','Scenario','ScenarioSeats','ScenarioPassengers','ScenarioRPM','ScenarioASM','FareUSD','FuelGallons','FuelUSD','FixedUSD','VariableUSD','RevenueUSD','OperatingCostUSD','ProfitUSD','CO2Kg','BreakEvenLF','CapacityChange','FareChange','FuelPriceChange','Evidence']
    return x[cols]

def all_scenarios(traffic):
    cfg=CONFIG['scenario']
    return pd.concat([economics(traffic), economics(traffic,'Growth',cfg['fare_change'],0,cfg['capacity_change']),economics(traffic,'Fuel stress',0,cfg['fuel_price_change'],0)],ignore_index=True)
