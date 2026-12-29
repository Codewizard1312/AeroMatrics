from pathlib import Path
import json, hashlib
ROOT=Path(__file__).resolve().parents[1]
CUR=ROOT/'data'/'curated'
MODELS=ROOT/'models'
CONFIG=json.loads((ROOT/'config/default.json').read_text())
def path(name): return CUR/f'{name}.csv'
def save(df,name):
    CUR.mkdir(parents=True,exist_ok=True)
    df.to_csv(path(name),index=False,float_format='%.6f')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write_json(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,indent=2,allow_nan=False,default=str)+'\n')
