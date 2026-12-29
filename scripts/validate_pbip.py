"""Static validation against Microsoft's PBIP/PBIR JSON schemas and source specs.
Usage: python scripts/validate_pbip.py /path/to/microsoft-json-schemas
Desktop execution and native rendering are separate checks.
"""
import base64, gzip, hashlib, json, re, sys
from pathlib import Path
from collections import Counter
from jsonschema import Draft7Validator, RefResolver
ROOT=Path(__file__).resolve().parents[1]
schemas=Path(sys.argv[1])
store={}
for f in schemas.rglob('*.json'):
    try:
        d=json.loads(f.read_text(encoding='utf-8-sig'))
        if isinstance(d,dict) and '$id' in d:
            store[d['$id']]=d
            store['https://developer.microsoft.com/json-schemas/'+f.relative_to(schemas).as_posix()]=d
    except Exception: pass
spec=json.loads((ROOT/'powerbi/model-spec.json').read_text())
layout=json.loads((ROOT/'powerbi/report-layout.json').read_text())
report=ROOT/'AeroMetrics.Report'
sem=ROOT/'AeroMetrics.SemanticModel'
files=[ROOT/'AeroMetrics.pbip',report/'definition.pbir',sem/'definition.pbism',*report.joinpath('definition').rglob('*.json')]
errs=[]; counts=Counter()
for f in files:
    d=json.loads(f.read_text())
    schema=store[d['$schema']]
    validator=Draft7Validator(schema,resolver=RefResolver.from_schema(schema,store=store))
    for err in validator.iter_errors(d):errs.append((str(f.relative_to(ROOT)),list(err.path),err.message))
    if f.name=='visual.json':
        v=d['visual'];counts[v['visualType']]+=1
        pos=d['position']
        assert 0<=pos['x'] and 0<=pos['y'] and pos['x']+pos['width']<=1600 and pos['y']+pos['height']<=900
        for role in v.get('query',{}).get('queryState',{}).values():
            for p in role['projections']:
                field=p['field']
                if 'Aggregation' in field:field=field['Aggregation']['Expression']
                name,q=next(iter(field.items())); table=q['Expression']['SourceRef']['Entity']; prop=q['Property']
                assert table in spec['tables']
                assert (prop in spec['tables'][table] if name=='Column' else table==spec['measure_home'] and prop in spec['measures']),(table,prop)
if errs:
    for e in errs[:30]:print(e)
    print(len(errs),'schema errors');sys.exit(1)
pmeta=json.loads((report/'definition/pages/pages.json').read_text())
assert len(pmeta['pageOrder'])==len(layout['pages'])==12
for pid,page in zip(pmeta['pageOrder'],layout['pages']):
    folder=report/'definition/pages'/pid
    d=json.loads((folder/'page.json').read_text()); assert d['displayName']==page['name']
    vs=[json.loads(f.read_text()) for f in folder.glob('visuals/*/visual.json')]
    assert len(vs)==34
    links=[]
    for v in vs:
        if v['visual']['visualType']=='actionButton':
            links.append(v['visual']['visualContainerObjects']['visualLink'][0]['properties']['navigationSection']['expr']['Literal']['Value'].strip("'"))
    assert set(links)==set(pmeta['pageOrder'])
    # Ensure separately placed visuals do not overlap, except intentional sidebar background.
    rects=[r['position'] for r in vs if r['visual']['visualType']!='basicShape']
    for i,a in enumerate(rects):
        for b in rects[i+1:]:
            assert not (a['x']<b['x']+b['width'] and b['x']<a['x']+a['width'] and a['y']<b['y']+b['height'] and b['y']<a['y']+a['height']), (pid,a,b)
manifest=json.loads((ROOT/'powerbi/pbip-data-manifest.json').read_text())
for t in spec['tables']:
    data=(sem/'definition/tables'/f'{t}.tmdl').read_text()
    match=re.search(r'Payload = Text.Combine\(\{(.*?)\}, ""\)',data,re.S)
    raw=gzip.decompress(base64.b64decode(''.join(re.findall(r'"([A-Za-z0-9+/=]+)"',match[1]))))
    assert hashlib.sha256(raw).hexdigest()==manifest[t]['csv_sha256']
    assert raw==(ROOT/'data/curated'/f'{t}.csv').read_bytes()
    assert len(re.findall(r'^\tcolumn ',data,re.M))==len(spec['tables'][t])
    assert 'RootFolder' not in data and 'File.Contents' not in data
    if t==spec['measure_home']:
        assert len(re.findall(r'^\tmeasure ',data,re.M))==len(spec['measures'])
rels=(sem/'definition/relationships.tmdl').read_text()
assert len(re.findall(r'^relationship ',rels,re.M))==len(spec['relationships'])
print(json.dumps({'schema_validated_files':len(files),'pages':len(pmeta['pageOrder']),'visuals':dict(counts),'total_visuals':sum(counts.values()),'tables':len(spec['tables']),'measures':len(spec['measures']),'relationships':len(spec['relationships']),'embedded_csv_integrity':'all matched','geometry':'all in bounds; intentional sidebar layering only','desktop_test':'not run'},indent=2))
