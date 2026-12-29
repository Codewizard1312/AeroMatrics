"""Restore the two large generated outputs included as a verified compressed archive."""
from pathlib import Path
from zipfile import ZipFile
import argparse,hashlib,json
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--force',action='store_true',help='replace different existing generated output')
args=parser.parse_args()
manifest=json.loads((root/'artifacts/generated-outputs-manifest.json').read_text())
with ZipFile(root/'artifacts/AeroMetrics-generated-outputs.zip') as archive:
    if archive.testzip() is not None: raise RuntimeError('Archive integrity failure')
    for name,meta in manifest.items():
        if name not in {'data/aerometrics.sqlite','preview/AeroMetrics-demo.html'}: raise RuntimeError('Unexpected path')
        b=archive.read(name)
        if len(b)!=meta['bytes'] or hashlib.sha256(b).hexdigest()!=meta['sha256']: raise RuntimeError('Invalid artifact '+name)
        target=root/name
        if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest()==meta['sha256']:
            print('Already verified:',name); continue
        if target.exists() and not args.force: raise RuntimeError('Existing different output; use --force to replace '+name)
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
        print('Restored and verified:',name)
