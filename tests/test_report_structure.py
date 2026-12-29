import unittest,json,pandas as pd
from src.common import *
class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.P=ROOT/'powerbi'
        cls.model=json.loads((cls.P/'model-spec.json').read_text())
        cls.layout=json.loads((cls.P/'report-layout.json').read_text())
    def test_pages(self):
        p=self.layout['pages'];self.assertEqual(len(p),12);self.assertEqual(len({x['page_id'] for x in p}),12)
        self.assertEqual(len(self.model['measures']),101)
        for x in p:self.assertEqual(x['canvas'],{'width':1600,'height':900})
    def test_bindings(self):
        for page in self.layout['pages']:
            for k in page['kpis']:self.assertIn(k,self.model['measures'])
            for v in page['visuals']:
                for name in v['values']:self.assertIn(name,self.model['measures'])
                for key in [v['axis']]+v.get('columns',[]):
                    tab,col=key.split('.');self.assertIn(col,self.model['tables'][tab])
    def test_positions(self):
        for p in self.layout['pages']:
            a=p['visuals']+p['cards']+p['filters']+[p['navigation'],p['header'],p['footer']]
            for x in a:
                self.assertGreaterEqual(x['x'],0);self.assertTrue(x['x']+x['width']<=1600 and x['y']+x['height']<=900)
            for i,x in enumerate(a):
                for y in a[i+1:]:
                    overlap=x['x']<y['x']+y['width'] and y['x']<x['x']+x['width'] and x['y']<y['y']+y['height'] and y['y']<x['y']+x['height']
                    self.assertFalse(overlap,(p['name'],x,y))
    def test_relations(self):
        for r in self.model['relationships']:
            a=pd.read_csv(path(r['fact']),usecols=[r['foreign_key']]); b=pd.read_csv(path(r['dimension']),usecols=[r['primary_key']])
            self.assertTrue(b[r['primary_key']].is_unique);self.assertTrue(a[r['foreign_key']].isin(b[r['primary_key']]).all())
            self.assertEqual(r['direction'],'single'); self.assertTrue(r['fact'].startswith('Fact') and r['dimension'].startswith('Dim'))
    def test_csv_columns(self):
        for tab,c in self.model['tables'].items(): self.assertEqual(list(pd.read_csv(path(tab),nrows=1).columns),list(c))
    def test_theme_json(self):
        d=json.loads((self.P/'theme/aerometrics-theme.json').read_text());self.assertEqual(d['name'],'AeroMetrics Midnight')
