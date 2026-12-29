"""Public national aggregate forecast, rolling-origin evaluation, no linkage to demo routes."""
import numpy as np,pandas as pd
from .common import *
def predict(y,h,method):
    if len(y)<12: raise ValueError('Need 12 consecutive observed months')
    base=np.array([y[-12+(i%12)] for i in range(h)])
    if method=='Seasonal naive': return base
    if method=='Moving average': return np.repeat(np.mean(y[-3:]),h)
    if method=='Seasonal drift':
        if len(y)<24:return base
        return np.maximum(0,base+np.mean(y[-12:]-y[-24:-12]))
    raise ValueError(method)
def scores(a,p):
    return {'mae_millions':float(np.mean(abs(a-p))),'rmse_millions':float(np.sqrt(np.mean((a-p)**2))),'wape':float(np.sum(abs(a-p))/np.sum(abs(a)))}
def main():
    df=pd.read_csv(ROOT/'data/public/bts_passengers_monthly.csv',parse_dates=['Month'])
    assert df.Month.is_monotonic_increasing and len(df)==48
    y=df.PassengersMillions.to_numpy(); methods=['Seasonal naive','Moving average','Seasonal drift']
    # Fixed 2024 year end origin; validation Jan–Jun 2025. Test July–Dec 2025 after validation.
    vp={m:predict(y[:36],6,m) for m in methods}
    vs={m:scores(y[36:42],p) for m,p in vp.items()}; best=min(vs,key=lambda m:vs[m]['mae_millions'])
    tpred=predict(y[:42],6,best); base=predict(y[:42],6,'Seasonal naive')
    residuals=[]
    # Independent pre-test rolling-origin residuals, 2024–Jun 2025; six horizons.
    for origin in range(24,37):
        h=min(6,42-origin)
        residuals.extend(abs(y[origin:origin+h]-predict(y[:origin],h,best)))
    q=float(np.quantile(residuals,.9,method='higher'))
    fut=predict(y,6,best)
    result={'scope':'US scheduled airlines domestic + international, non-seasonally adjusted, millions; rounded published observations','model':best,'validation_period':['2025-01','2025-06'],'test_period':['2025-07','2025-12'],'forecast_origin':'2025-12-31','forecast_period':['2026-01','2026-06'],'validation_metrics':vs,'held_out_test':scores(y[42:48],tpred),'baseline_test':scores(y[42:48],base),'interval_method':'empirical 90th percentile absolute residual from pre-test rolling origins (not guaranteed 90% coverage)','interval_half_width_millions':q,'test_coverage':float(np.mean(abs(y[42:48]-tpred)<=q))}
    write_json(MODELS/'metrics/demand.json',result)
    future=pd.date_range('2026-01-01',periods=6,freq='MS')
    rows=[]
    for i,z in enumerate(y): rows.append([df.Month.iloc[i].strftime('%Y-%m-%d'),'Actual',z,np.nan,np.nan,np.nan,'PUBLIC','Observed',None])
    for i,z in enumerate(tpred): rows.append([df.Month.iloc[42+i].strftime('%Y-%m-%d'),'Backtest',y[42+i],z,max(0,z-q),z+q,'DERIVED',best,'2025-06-30'])
    for i,z in enumerate(fut): rows.append([future[i].strftime('%Y-%m-%d'),'Forecast',np.nan,z,max(0,z-q),z+q,'DERIVED',best,'2025-12-31'])
    save(pd.DataFrame(rows,columns=['Month','Series','ActualMillions','PredictedMillions','LowerMillions','UpperMillions','Evidence','Method','ForecastOrigin']),'FactDemandForecast')
    return result
