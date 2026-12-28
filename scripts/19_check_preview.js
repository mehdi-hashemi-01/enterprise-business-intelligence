const fs=require('fs'),vm=require('vm');
const html=fs.readFileSync(require('path').join(__dirname,'../powerbi/preview/ExecutiveDashboard.html'),'utf8');
const script=html.split('<script>')[1].split('</script>')[0];
const els={};
const element=id=>els[id]??=( {style:{},innerHTML:'',textContent:'',value:'',dataset:{},classList:{toggle(){}},getBoundingClientRect:()=>({width:720,height:300}),getContext:()=>new Proxy({},{get:()=>()=>{},set:()=>true})});
const document={getElementById:element,querySelector:element,querySelectorAll:()=>['overview','commercial','customers','geo','finance','budget','inventory','planning'].map(x=>({...element(x),dataset:{page:x}}))};
const context=vm.createContext({document,window:{devicePixelRatio:1,addEventListener(){},innerWidth:1600},requestAnimationFrame:f=>f(),console});
vm.runInContext(script,context);
const test=(s)=>{if(!vm.runInContext(s,context))throw new Error(s)};
test("$('content').innerHTML.includes('71.32M')");
for(let name of ['overview','commercial','customers','geo','finance','budget','inventory','planning']){vm.runInContext("page='"+name+"';render()",context);test("$('content').innerHTML.length>300");}
vm.runInContext("page='overview';currency='CAD';channel='Internet';render()",context);test("$('content').innerHTML.includes('CAD') && !$('content').innerHTML.includes('Reseller')");
vm.runInContext("currency='DEM';channel='Reseller';render()",context);test("$('content').innerHTML.includes('No observed sales group')");
vm.runInContext("page='budget';currency='EUR';render()",context);test("$('content').innerHTML.includes('—')");
vm.runInContext("$('reset').onclick();page='overview';render()",context);test("$('content').innerHTML.includes('71.32M')");
console.log('PASS: JS data rendering for all eight sections, selector/reset logic and missing-group handling (mock DOM; not a browser rendering test).');
