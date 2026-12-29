#!/usr/bin/env python
import sys,argparse,sqlite3,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.common import *
from src import build_model_data,train_delay,forecast_demand,validate,ingest
import pandas as pd
def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--flights',nargs='+'); parser.add_argument('--traffic',nargs='+')
    args=parser.parse_args()
    if bool(args.flights)!=bool(args.traffic): parser.error('Supply both BTS flight and traffic exports or neither')
    if args.flights:
        f,c=ingest.normalize_flights(ingest.read_files(args.flights)); t=ingest.normalize_traffic(ingest.read_files(args.traffic))
        # Do not link synthetic survey responses to public flight identities.
        cust=build_model_data.generate()[3]; cust['Airline']='Unlinked scenario operator'; cust['Route']='Unlinked'; cust['Origin']='Unknown'; cust['Destination']='Unknown'
    else: f,c,t,cust=build_model_data.generate()
    build_model_data.build(f,c,t,cust,bool(args.flights)); quality=validate.check()
    delay=train_delay.main(); demand=forecast_demand.main()
    # Isolate public national series and every generated dataset in provenance ledger.
    public=ROOT/'data/public/bts_passengers_monthly.csv'
    manifest=[{'Dataset':public.name,'Publisher':'US Department of Transportation, Bureau of Transportation Statistics','SourceURL':'https://www.bts.gov/newsroom/monthly-passengers-us-scheduled-airlines-domestic-international-january-2022-january-2025 ; https://www.bts.gov/newsroom/monthly-passengers-us-scheduled-airlines-domestic-international-december-2022-december','Retrieved':'2026-12-29','Period':'2022-01 to 2025-12','Terms':'US federal statistical tables; attribute BTS','SHA256':sha(public),'Rows':48,'Grain':'National month','Evidence':'PUBLIC','Fields':'Month,PassengersMillions,Evidence','Limitations':'Rounded millions; domestic + international, not seasonally adjusted'}]
    for p in [*(args.flights or []),*(args.traffic or [])]:
        q=Path(p); manifest.append({'Dataset':q.name,'Publisher':'US BTS (user-supplied export; verify origin)','SourceURL':'https://www.transtats.bts.gov/','Retrieved':'User supplied','Period':'See curated dates','Terms':'Verify export terms','SHA256':sha(q),'Rows':len(pd.read_csv(q)),'Grain':'Source CSV','Evidence':'PUBLIC','Fields':'See source','Limitations':'User-provided; no independent direct download'})
    for q in sorted(CUR.glob('*.csv')):
        z=pd.read_csv(q); cl='DERIVED'
        if 'Evidence' in z and z.Evidence.nunique()==1: cl=str(z.Evidence.iloc[0])
        manifest.append({'Dataset':q.name,'Publisher':'AeroMetrics pipeline','SourceURL':'Local generated; trace code','Retrieved':'Rebuild','Period':'See dataset','Terms':'Source terms apply','SHA256':sha(q),'Rows':len(z),'Grain':'See data dictionary','Evidence':cl,'Fields':','.join(z.columns),'Limitations':'Not actual airline accounts when SIMULATED'})
    pd.DataFrame(manifest).to_csv(ROOT/'data/source_manifest.csv',index=False)
    db=ROOT/'data/aerometrics.sqlite'
    if db.exists(): db.unlink()
    with sqlite3.connect(db) as conn:
        for q in sorted(CUR.glob('*.csv')): pd.read_csv(q).to_sql(q.stem,conn,index=False,if_exists='replace',chunksize=1000)
        for q in sorted((ROOT/'sql').glob('*.sql')): conn.executescript(q.read_text())
        bad=conn.execute('SELECT check_name,failures FROM quality_checks WHERE failures<>0').fetchall()
        if bad: raise AssertionError(bad)
        sqlchecks=[dict(check_name=r[0],failures=r[1]) for r in conn.execute('SELECT check_name,failures FROM quality_checks')]
        write_json(ROOT/'docs/sql-quality.json',sqlchecks)
    print('Data pipeline PASS:',quality['rows']); print('Delay:',delay['held_out_test']); print('Demand:',demand['held_out_test'])
    if (ROOT/'scripts/build_powerbi_assets.py').exists(): subprocess.run([sys.executable,str(ROOT/'scripts/build_powerbi_assets.py')],check=True)
    if (ROOT/'scripts/build_preview.py').exists(): subprocess.run([sys.executable,str(ROOT/'scripts/build_preview.py')],check=True)
if __name__=='__main__': main()
