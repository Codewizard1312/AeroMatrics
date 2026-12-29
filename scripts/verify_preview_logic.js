// Deterministic DOM/canvas mock. This validates browser JavaScript execution and state,
// not visual rendering or CSS screenshot correctness.
const fs=require('fs'),path=require('path'),vm=require('vm');
const root=path.join(__dirname,'..'),html=fs.readFileSync(path.join(root,'preview/AeroMetrics-demo.html'),'utf8');
const raw=html.slice(html.indexOf('const RAW=')+'const RAW='.length,html.indexOf('; //',html.indexOf('const RAW='))>0?html.indexOf('; //',html.indexOf('const RAW=')):html.indexOf('; const $=',html.indexOf('const RAW=')));
let script=fs.readFileSync(path.join(root,'preview/app.js'),'utf8');
const start=html.indexOf('const RAW='),end=html.lastIndexOf('; '+script);
if(end<0)throw new Error('Embedded data boundary missing');
const data=JSON.parse(html.slice(start+'const RAW='.length,end));
class Element {
 constructor(tag){this.tagName=tag;this.children=[];this._text='';this.style={};this.value='';this.hidden=false;this.clientWidth=420;this.clientHeight=190;this.isConnected=true;this.listeners={};this.classList={toggle:()=>{}};}
 append(...x){this.children.push(...x)}
 replaceChildren(...x){this.children=x;this._text=''}
 set textContent(v){this._text=String(v);this.children=[]}
 get textContent(){return this._text+this.children.map(x=>x.textContent??'').join('')}
 setAttribute(){}
 addEventListener(name,cb){this.listeners[name]=cb}
 getContext(){return new Proxy({},{get:()=>()=>{}})}
}
const ids={}; for(const id of ['navigation','year','airline','route','scenario','threshold','thresholdRow','thresholdLabel','customRow','fare','fuel','capacity','fareValue','fuelValue','capacityValue','reset','cards','panels','pageTitle','category','evidence','scope']) ids[id]=new Element('div');
ids.scenario.value='Baseline';ids.threshold.value='22';for(let k of ['fare','fuel','capacity'])ids[k].value='0';
const ctx={RAW:data,document:{getElementById:id=>ids[id],createElement:t=>new Element(t),createTextNode:t=>{let e=new Element('#text');e.textContent=t;return e}},window:{addEventListener(){},scrollTo(){}},requestAnimationFrame:cb=>cb(),devicePixelRatio:1,console,clearTimeout,setTimeout};
vm.createContext(ctx);vm.runInContext(script,ctx);
const checks=[];
function assert(v,msg){if(!v)throw new Error(msg)}
function kpi(idx){return ids.cards.children[idx].children[1].textContent}
for(let i=0;i<12;i++){
 ids.navigation.children[i].onclick();
 assert(ids.cards.children.length===6&&ids.panels.children.length===6,'Page cards/panels '+i);
 let before=kpi(0);ids.year.value='2024';ids.airline.value=ids.airline.children[0].value;ids.route.value=ids.route.children[0].value;ids.year.listeners.change();
 assert(ids.cards.children.length===6&&ids.panels.children.length===6,'Filtered page failure '+i);
 ids.reset.onclick();assert(ids.year.value===''&&ids.airline.value===''&&ids.route.value==='','Reset failure');
 assert(kpi(0)===before,'Reset values do not restore page '+i);
 checks.push({page:i+1,title:ids.pageTitle.textContent,logic:'PASS',six_cards:true,six_panels:true,filter_reset:true});
}
ids.navigation.children[5].onclick();let before=kpi(1);ids.scenario.value='Fuel stress';ids.scenario.listeners.change();assert(before!==kpi(1),'Fuel scenario does not update cost');
ids.scenario.value='Custom';ids.fuel.value='30';ids.scenario.listeners.change();assert(kpi(1)!==before,'Custom fuel does not update');
ids.navigation.children[11].onclick();ids.reset.onclick();before=kpi(4);ids.threshold.value='70';ids.threshold.listeners.change();assert(before!==kpi(4),'Threshold does not alter precision');
ids.year.value='1900';ids.year.listeners.change();assert(ids.panels.children.length===6,'Empty selection failure');
const report={runtime:process.version,kind:'JavaScript logic using DOM/canvas mock; no visual browser render',pages:checks,scenario_change:'PASS',custom_scenario:'PASS',threshold_change:'PASS',empty_selection:'PASS',errors:[]};
fs.writeFileSync(path.join(root,'docs/preview-logic-verification.json'),JSON.stringify(report,null,2)+'\n');
console.log('PASS: 12 pages, 6 panels and cards each, filters and reset, preset/custom scenario, dynamic threshold, empty selection.');
