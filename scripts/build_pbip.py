"""Build the native PBIP/PBIR/TMDL project from the reproducible source assets.
Run with the standard Python library. The bundled snapshot uses gzip/base64 in
Power Query; no services, credentials or local data paths are required.
"""
import base64, gzip, hashlib, json, re, uuid
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
REPORT=ROOT/'AeroMetrics.Report'
SEM=ROOT/'AeroMetrics.SemanticModel'
DEF=REPORT/'definition'
SOURCE=ROOT/'powerbi'
SPEC=json.loads((SOURCE/'model-spec.json').read_text())
LAYOUT=json.loads((SOURCE/'report-layout.json').read_text())
SCHEMA='https://developer.microsoft.com/json-schemas/fabric/'
DR='item/report/definition/'
BG='#071525'; PANEL='#10243A'; NAV='#091B2D'; FG='#F1F5F9'; MUTED='#9DB1C4'; ACCENT='#22D3EE'; BORDER='#254358'
NAMESPACE=uuid.UUID('780abde3-a58a-4077-aa83-2d6239847ca6')
def uid(s): return uuid.uuid5(NAMESPACE,s).hex[:20]
def tag(s): return str(uuid.uuid5(NAMESPACE,s))
def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(data,encoding='utf-8')
def js(path,schema,**data): write(path,json.dumps({'$schema':SCHEMA+schema+'/schema.json',**data},indent=2,ensure_ascii=False)+'\n')
def lit(v): return {'expr':{'Literal':{'Value':v}}}
def st(v): return lit("'"+v.replace("'","''")+"'")
def b(v): return lit('true' if v else 'false')
def num(v): return lit(str(v)+'D')
def color(c): return {'solid':{'color':st(c)}}
def props(**p): return [{'properties':p}]
def states(base,default,hover=None):
    r=[{'properties':base},{'properties':default,'selector':{'id':'default'}}]
    if hover: r.append({'properties':hover,'selector':{'id':'hover'}})
    return r

def make_model():
    js(ROOT/'AeroMetrics.pbip','pbip/pbipProperties/1.0.0',version='1.0',artifacts=[{'report':{'path':REPORT.name}}],settings={'enableAutoRecovery':True})
    js(SEM/'definition.pbism','item/semanticModel/definitionProperties/1.0.0',version='4.2',settings={})
    d=SEM/'definition'
    write(d/'database.tmdl','database\n\tcompatibilityLevel: 1567\n')
    names=list(SPEC['tables'])
    write(d/'model.tmdl','model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: en-US\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\nannotation __PBI_TimeIntelligenceEnabled = 0\nannotation PBI_QueryOrder = '+json.dumps(names)+'\n\n'+''.join('ref table '+n+'\n' for n in names))
    primary={(r['dimension'],r['primary_key']) for r in SPEC['relationships']}
    manifest={}
    original=(SOURCE/'AeroMetrics_Model.tmdl').read_text()
    for t,cols in SPEC['tables'].items():
        chunks=['table '+t,'\tlineageTag: '+tag(t)]
        if t=='DimDate': chunks.append('\tdataCategory: Time')
        if t==SPEC['measure_home']:
            for m,s in SPEC['measures'].items():
                ex=s['expression']
                if '\n' in ex:
                    chunks += ["\n\tmeasure '"+m.replace("'","''")+"' = "+'\n'.join(['']+['\t\t\t'+line for line in ex.splitlines()])]
                else:
                    chunks += ["\n\tmeasure '"+m.replace("'","''")+"' = "+ex]
                chunks+=['\t\tformatString: '+s['format'],'\t\tdisplayFolder: '+s['folder'],'\t\tlineageTag: '+tag(t+'.'+m)]
        for c,(typ,_) in cols.items():
            chunks+=['\n\tcolumn '+c,'\t\tdataType: '+typ,'\t\tlineageTag: '+tag(t+'.'+c),'\t\tsummarizeBy: none','\t\tsourceColumn: '+c]
            if typ=='dateTime': chunks+=['\t\tformatString: yyyy-MM-dd' if c!='Month' else '\t\tformatString: MMM yyyy']
            if (t,c) in primary: chunks+=['\t\tisKey']
            if (t,c)==('DimMonth','MonthLabel'):chunks+=['\t\tsortByColumn: YearMonthSort']
            if (t,c)==('DimDate','MonthLabel'):chunks+=['\t\tsortByColumn: Month']
            if (t,c)==('DimDate','Weekday'):chunks+=['\t\tsortByColumn: DayOfWeek']
        raw=(ROOT/'data'/'curated'/f'{t}.csv').read_bytes()
        payload=base64.b64encode(gzip.compress(raw,compresslevel=9,mtime=0)).decode()
        parts=[payload[i:i+8192] for i in range(0,len(payload),8192)]
        query=(SOURCE/'powerquery'/f'{t}.pq').read_text().strip()
        query=query.replace('let\n','let\n    Payload = Text.Combine({\n        '+',\n        '.join('"'+p+'"' for p in parts)+'\n    }, ""),\n',1)
        query=re.sub(r'File\.Contents\(RootFolder & "[^"]+"\)', 'Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.GZip)',query)
        assert 'File.Contents' not in query and 'RootFolder' not in query
        assert gzip.decompress(base64.b64decode(''.join(parts)))==raw
        chunks += ['\n\tpartition '+t+' = m','\t\tmode: import','\t\tsource =']+['\t\t\t\t'+q for q in query.splitlines()]+['\n\tannotation PBI_ResultType = Table']
        write(d/'tables'/f'{t}.tmdl','\n'.join(chunks)+'\n')
        manifest[t]={'csv_sha256':hashlib.sha256(raw).hexdigest(),'raw_bytes':len(raw),'compressed_bytes':len(base64.b64decode(payload))}
    rel=[]
    for r in SPEC['relationships']:
        f=r['fact']+'.'+r['foreign_key']; t=r['dimension']+'.'+r['primary_key']
        rel+=['relationship '+tag(f+'->'+t),'\tfromColumn: '+f,'\ttoColumn: '+t,'']
    write(d/'relationships.tmdl','\n'.join(rel))
    write(ROOT/'powerbi'/'pbip-data-manifest.json',json.dumps(manifest,indent=2)+'\n')

def projection(t,c,kind,avg=False):
    source={'Expression':{'SourceRef':{'Entity':t}},'Property':c}
    field={kind:source}
    q=t+'.'+c
    if avg:
        field={'Aggregation':{'Expression':field,'Function':1}}
        q='Avg('+q+')'
    p={'field':field,'queryRef':q}
    if kind=='Column' and not avg:p['active']=True
    return p
def col(s,avg=False): return projection(*s.split('.',1),'Column',avg)
def meas(s): assert s in SPEC['measures'],s; return projection(SPEC['measure_home'],s,'Measure')
def query(**roles):return {'queryState':{r:{'projections':p} for r,p in roles.items()}}
def sort(q,p,direction):
    q['sortDefinition']={'sort':[{'field':p['field'],'direction':direction}]}
def panel(title,size=11):
    return {'title':props(show=b(True),text=st(title),fontColor=color(FG),fontSize=num(size),alignment=st('left')),
            'background':props(show=b(True),color=color(PANEL),transparency=num(0)),
            'border':props(show=b(True),color=color(BORDER)),
            'visualHeader':props(show=b(False))}
def flat():
    return {'background':props(show=b(False)), 'visualHeader':props(show=b(False)), 'border':props(show=b(False))}
def text_obj(lines):
    return {'visualType':'textbox','objects':{'general':props(paragraphs=[{'textRuns':[{'value':t,'textStyle':{'fontFamily':'Segoe UI','fontSize':str(s)+'pt','fontWeight':'bold' if bold else 'normal','color':c}}]} for t,s,c,bold in lines])},'visualContainerObjects':flat()}
def nav_button(label,target,active):
    return {'visualType':'actionButton','objects':{
        'icon':states({'show':b(False)},{'shapeType':st('blank')}),
        'outline':props(show=b(False)),
        'text':states({'show':b(True)},{'text':st(label),'fontColor':color(ACCENT if active else FG),'verticalAlignment':st('middle'),'horizontalAlignment':st('left'),'fontSize':num(12),'leftMargin':lit('12L')}),
        'fill':states({'show':b(True)},{'fillColor':color('#173B50' if active else NAV),'transparency':num(0)},{'fillColor':color('#254358'),'transparency':num(0)})},
        'visualContainerObjects':{**flat(),'visualLink':props(show=b(True),type=st('PageNavigation'),navigationSection=st(target),tooltip=st(label))}}
def shape():
    return {'visualType':'basicShape','objects':{'general':props(shapeType=st('rectangle')),'line':props(lineColor=color(NAV),weight=num(0)),'fill':props(fillColor=color(NAV))},'visualContainerObjects':flat()}
def title_short(name):
    # The page's evidence banner identifies simulated economics; avoid redundant KPI prefixes.
    s=name.replace('Simulated ','').replace('Public National ','National ').replace('Non-Diverted Operated Flights','Non-diverted flights').replace('Mean Positive Delay Min','Avg positive delay (min)').replace('National Backtest ','Backtest ').replace('Scenario ','')
    return s
def card(n):
    return {'visualType':'card','query':query(Values=[meas(n)]),'objects':{'labels':props(color=color(ACCENT),fontSize=num(25)),'categoryLabels':props(show=b(False))},'visualContainerObjects':panel(title_short(n),10),'drillFilterOtherVisuals':True}
def slicer(field):
    title={'MonthLabel':'Month','Airline':'Airline','Route':'Route','Origin':'Origin airport','Scenario':'Scenario'}[field.split('.')[1]]
    return {'visualType':'slicer','query':query(Values=[col(field)]),'objects':{'data':props(mode=st('Dropdown')),'header':props(show=b(False)), 'items':props(fontColor=color(FG),textSize=num(10)),'selection':props(singleSelect=b(title=='Scenario'),selectAllCheckboxEnabled=b(title!='Scenario'))},'visualContainerObjects':panel(title,10),'drillFilterOtherVisuals':True}
def chart(v):
    cat=col(v['axis']); vals=[meas(m) for m in v['values']] or [col(s,True) for s in v['columns']]
    kind=v['kind']
    ismat=kind=='matrix'
    qry=query(**({'Rows':[cat],'Values':vals} if ismat else {'Category':[cat],'Y':vals}))
    if not ismat: sort(qry,vals[0] if kind=='bar' else cat,'Descending' if kind=='bar' else 'Ascending')
    if ismat:
        obj={'grid':props(gridHorizontal=b(True),gridHorizontalColor=color(BORDER),textSize=num(10),rowPadding=num(4)),
             'columnHeaders':props(fontColor=color(FG),backColor=color('#173B50'),fontSize=num(10)),
             'rowHeaders':props(fontColor=color(FG),backColor=color(PANEL),fontSize=num(10)),
             'values':props(fontColorPrimary=color(FG),backColorPrimary=color(PANEL),fontColorSecondary=color(FG),backColorSecondary=color('#132B43'),fontSize=num(10))}
    else:
        obj={'categoryAxis':props(labelColor=color(MUTED),showAxisTitle=b(False),fontSize=num(10)),
             'valueAxis':props(labelColor=color(MUTED),showAxisTitle=b(False),fontSize=num(10),gridlineColor=color(BORDER)),
             'legend':props(show=b(len(vals)>1),position=st('Top'),showTitle=b(False),labelColor=color(FG),fontSize=num(9)),
             'labels':props(show=b(False))}
    return {'visualType':{'line':'lineChart','bar':'clusteredBarChart','column':'clusteredColumnChart','matrix':'pivotTable'}[kind],'query':qry,'objects':obj,'visualContainerObjects':panel(v['title'],11),'drillFilterOtherVisuals':True}

def make_report():
    js(REPORT/'definition.pbir','item/report/definitionProperties/2.0.0',version='4.0',datasetReference={'byPath':{'path':'../'+SEM.name}})
    js(DEF/'version.json',DR+'versionMetadata/1.0.0',version='2.0.0')
    ver={'visual':'1.8.46','report':'2.0.46','page':'1.3.46'}
    theme=json.loads((SOURCE/'theme'/'aerometrics-theme.json').read_text())
    theme['name']='AeroMetricsMidnight'
    write(REPORT/'StaticResources'/'RegisteredResources'/'AeroMetricsMidnight.json',json.dumps(theme,indent=2)+'\n')
    # CY19SU12 is a built-in Power BI base theme; include the resource supplied with the report.
    basepath=REPORT/'StaticResources'/'SharedResources'/'BaseThemes'/'CY19SU12.json'
    if not basepath.exists(): raise FileNotFoundError('Place the built-in CY19SU12 base theme at '+str(basepath))
    js(DEF/'report.json',DR+'report/3.0.0',themeCollection={'baseTheme':{'name':'CY19SU12','reportVersionAtImport':ver,'type':'SharedResources'},'customTheme':{'name':'AeroMetricsMidnight','reportVersionAtImport':ver,'type':'RegisteredResources'}},resourcePackages=[{'name':'SharedResources','type':'SharedResources','items':[{'name':'CY19SU12','path':'BaseThemes/CY19SU12.json','type':'BaseTheme'}]},{'name':'RegisteredResources','type':'RegisteredResources','items':[{'name':'AeroMetricsMidnight','path':'AeroMetricsMidnight.json','type':'CustomTheme'}]}])
    labels=['Executive Overview','Passenger Traffic','Airport Operations','Flight Delays','Cancellations','Route Profitability','Fleet Utilization','Fuel & Sustainability','Ticket Pricing','Customer Experience','Seasonal Demand','Predictive Strategy']
    ids=['ReportSection'+uid(p['page_id']) for p in LAYOUT['pages']]
    js(DEF/'pages'/'pages.json',DR+'pagesMetadata/1.0.0',pageOrder=ids,activePageName=ids[0])
    for i,p in enumerate(LAYOUT['pages']):
        pid=ids[i]; folder=DEF/'pages'/pid
        js(folder/'page.json',DR+'page/2.0.0',name=pid,displayName=p['name'],displayOption='FitToPage',height=900,width=1600,objects={'background':props(color=color(BG),transparency=num(0))})
        z=0
        def add(key,pos,v):
            nonlocal z
            name=uid(pid+'/'+key)
            if isinstance(pos,dict): pos=tuple(pos[k] for k in ['x','y','width','height'])
            x,y,w,h=pos
            assert x>=0 and y>=0 and x+w<=1600 and y+h<=900
            js(folder/'visuals'/name/'visual.json',DR+'visualContainer/2.2.0',name=name,position={'x':x,'y':y,'z':z*1000,'width':w,'height':h,'tabOrder':z*1000},visual=v)
            z+=1
        add('sidebar',(0,0,218,900),shape())
        add('brand',(12,15,194,62),text_obj([('AEROMETRICS',17,ACCENT,True),('AVIATION INTELLIGENCE',9,MUTED,False)]))
        for j,label in enumerate(labels): add('nav'+str(j),(12,91+j*54,194,45),nav_button(label,ids[j],i==j))
        add('nav-footer',(12,815,194,58),text_obj([('Data & analytics',11,FG,True),('Evidence labeled per page',9,MUTED,False)]))
        add('header',p['header'],text_obj([(p['name'],24,FG,True),(p['evidence'],11,MUTED,False)]))
        for j,f in enumerate(p['filters']):add('slicer'+str(j),f,slicer(f['field']))
        for j,c in enumerate(p['cards']):add('kpi'+str(j),c,card(c['measure']))
        for j,v in enumerate(p['visuals']):add('chart'+str(j),v,chart(v))
        add('footer',p['footer'],text_obj([(p['footer']['text'],9,MUTED,False)]))

if __name__=='__main__':
    make_model();make_report()
    print('Built PBIP, native PBIR pages, portable TMDL tables and data manifest.')
