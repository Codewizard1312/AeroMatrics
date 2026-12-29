import numpy as np,pandas as pd,joblib
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score,roc_auc_score,precision_score,recall_score,f1_score,brier_score_loss,confusion_matrix
from .common import *

CATEGORICAL=['Airline','Origin','Destination']
NUMERIC=['ScheduledHour','DayOfWeek','MonthOfYear','DistanceMiles']
FEATURES=CATEGORICAL+NUMERIC

def metrics(y,p,threshold):
    pred=p>=threshold
    return dict(pr_auc=float(average_precision_score(y,p)),roc_auc=float(roc_auc_score(y,p)),precision=float(precision_score(y,pred,zero_division=0)),recall=float(recall_score(y,pred,zero_division=0)),f1=float(f1_score(y,pred,zero_division=0)),brier=float(brier_score_loss(y,p)),confusion_matrix=confusion_matrix(y,pred,labels=[0,1]).tolist())
def main():
    f=pd.read_csv(path('FactFlights')); x=f.loc[f.IsArrivalEligible==1].copy().sort_values('Date')
    x=x.dropna(subset=FEATURES+['IsDelayed']); x['IsDelayed']=x.IsDelayed.astype(int)
    ds=sorted(x.Date.unique()); cut1=ds[int(.7*len(ds))]; cut2=ds[int(.85*len(ds))]
    train=x[x.Date<cut1]; val=x[(x.Date>=cut1)&(x.Date<cut2)]; test=x[x.Date>=cut2]
    if len(train)<100 or min(train.IsDelayed.nunique(),val.IsDelayed.nunique(),test.IsDelayed.nunique())<2: raise ValueError('Insufficient chronological binary classes')
    def prep(): return ColumnTransformer([('categorical',OneHotEncoder(handle_unknown='ignore',sparse_output=False),CATEGORICAL),('numeric',StandardScaler(),NUMERIC)])
    models={'Logistic regression':make_pipeline(prep(),LogisticRegression(max_iter=500,random_state=CONFIG['seed'])),
            'Histogram gradient boosting':make_pipeline(prep(),HistGradientBoostingClassifier(max_iter=80,max_leaf_nodes=15,random_state=CONFIG['seed']))}
    baseline=train.IsDelayed.mean(); results={}
    for name,m in models.items():
        m.fit(train[FEATURES],train.IsDelayed); proba=m.predict_proba(val[FEATURES])[:,1]
        results[name]=float(average_precision_score(val.IsDelayed,proba))
    best=max(results,key=results.get); model=models[best]; v=model.predict_proba(val[FEATURES])[:,1]
    thresholds=np.linspace(.08,.8,73); threshold=float(max(thresholds,key=lambda a:f1_score(val.IsDelayed,v>=a,zero_division=0)))
    p=model.predict_proba(test[FEATURES])[:,1]
    report={'model':best,'evidence':str(f.Evidence.iloc[0]),'prediction_cutoff':'scheduled departure minus 2h; static known schedule features only','features':FEATURES,'seed':CONFIG['seed'],'train_dates':[train.Date.min(),train.Date.max()],'validation_dates':[val.Date.min(),val.Date.max()],'test_dates':[test.Date.min(),test.Date.max()],'rows':{'train':len(train),'validation':len(val),'test':len(test)},'validation_pr_auc':results,'threshold':threshold,'baseline_prevalence':float(baseline),'baseline_test':metrics(test.IsDelayed,np.full(len(test),baseline),threshold),'held_out_test':metrics(test.IsDelayed,p,threshold)}
    # Subgroup review is retrospective on the test cohort, not tuning evidence.
    evaluation=test[['Airline','Origin','MonthOfYear','IsDelayed']].copy()
    evaluation['Probability']=p
    evaluation['Season']=evaluation.MonthOfYear.map(lambda v:'Winter' if v in (12,1,2) else 'Spring' if v in (3,4,5) else 'Summer' if v in (6,7,8) else 'Autumn')
    subgroup=[]
    for key in ['Airline','Origin','Season']:
        for label,part in evaluation.groupby(key):
            entries={'dimension':key,'group':str(label),'n':len(part),'positives':int(part.IsDelayed.sum())}
            if len(part)>=100 and part.IsDelayed.nunique()==2:
                entries.update(metrics(part.IsDelayed,part.Probability,threshold));entries['status']='evaluated'
            else: entries['status']='insufficient data'
            subgroup.append(entries)
    report['subgroups']=subgroup
    write_json(MODELS/'metrics/delay.json',report)
    (MODELS/'artifacts').mkdir(exist_ok=True,parents=True); joblib.dump(model,MODELS/'artifacts/delay.joblib',compress=3)
    # Export only out-of-time scored test rows for retrospective evaluation.
    risk=test[['FlightKey','Date','Month','Airline','Route','Origin','Destination','IsDelayed','Evidence']].copy()
    risk['Probability']=p; risk['HighRisk']=(p>=threshold).astype(int); risk['Threshold']=threshold; risk['ModelVersion']='delay-v1'; risk['Cohort']='Held-out test'; save(risk,'FactDelayRisk')
    bins=pd.cut(risk.Probability,np.linspace(0,1,11),include_lowest=True)
    cal=risk.groupby(bins,observed=True).agg(Count=('FlightKey','size'),MeanPrediction=('Probability','mean'),ObservedRate=('IsDelayed','mean')).reset_index(); cal['Band']=cal.Probability.astype(str); cal=cal.drop(columns='Probability'); save(cal,'DelayCalibration')
    return report
