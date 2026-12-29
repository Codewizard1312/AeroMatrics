import unittest,json,pandas as pd,numpy as np,joblib
from src.common import *
from src.train_delay import FEATURES
from src.forecast_demand import predict
from sklearn.metrics import average_precision_score
class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((MODELS/'metrics/delay.json').read_text());cls.p=json.loads((MODELS/'metrics/demand.json').read_text())
    def test_temporal_order(self):
        x=self.d
        self.assertLess(x['train_dates'][1],x['validation_dates'][0]);self.assertLess(x['validation_dates'][1],x['test_dates'][0])
        self.assertEqual(x['evidence'],'SIMULATED')
    def test_no_leakage(self):
        self.assertEqual(self.d['features'],FEATURES)
        self.assertFalse(set(FEATURES)&{'ArrivalDelayMin','DepartureDelayMin','IsDelayed','IsCancelled','IsDiverted','BlockMinutes','DelayMinutes'})
    def test_actual_model_artifact(self):
        m=joblib.load(MODELS/'artifacts/delay.joblib')
        f=pd.read_csv(path('FactFlights'));r=pd.read_csv(path('FactDelayRisk')); j=r[['FlightKey','Probability']].merge(f,on='FlightKey',validate='one_to_one')
        p=m.predict_proba(j[FEATURES])[:,1]
        self.assertTrue(np.allclose(p,j.Probability,atol=1e-6))
        self.assertAlmostEqual(average_precision_score(j.IsDelayed,p),self.d['held_out_test']['pr_auc'],places=8)
    def test_forecast_reproduction(self):
        public=pd.read_csv(path('FactNationalPassenger')); y=public.PassengersMillions.to_numpy(); p=predict(y[:42],6,self.p['model'])
        self.assertAlmostEqual(np.mean(abs(y[42:]-p)),self.p['held_out_test']['mae_millions'])
        f=pd.read_csv(path('FactDemandForecast')); fut=f.query("Series=='Forecast'")
        self.assertEqual(len(fut),6);self.assertTrue(fut.ActualMillions.isna().all());self.assertTrue(np.allclose(fut.PredictedMillions,predict(y,6,self.p['model'])))
        self.assertTrue((fut.LowerMillions<=fut.PredictedMillions).all() and (fut.PredictedMillions<=fut.UpperMillions).all())
    def test_subgroup_evidence(self):
        for dim in ['Airline','Origin','Season']:
            group=[x for x in self.d['subgroups'] if x['dimension']==dim]
            self.assertEqual(sum(x['n'] for x in group),self.d['rows']['test'])
    def test_insufficient_history(self):
        with self.assertRaises(ValueError): predict(np.array([1,2,3]),6,'Seasonal naive')
