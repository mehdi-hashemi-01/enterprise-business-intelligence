"""Optional publishing step. Requires Pandoc on PATH."""
from pathlib import Path
import subprocess, re, base64,json
import pandas as pd
root=Path(__file__).resolve().parents[1]
def load(n):
 return pd.read_csv(root/'reports/tables'/('20_'+n+'.csv'))
def html(file):
 text=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none',str(root/file)]).decode('utf-8')
 def pic(match):
  name=match[1]
  path=root/'assets/figures'/name
  return 'src="data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()+'"'
 return re.sub('src="../assets/figures/(.*?png)"',pic,text)
en=html('reports/20_executive_report.md')
fa=html('docs/20_strategy_fa.md')
def sections(s,l):
 i=iter(range(1,15))
 return re.sub('<h2.*?>',lambda m:'<h2 id="'+l+str(next(i))+'">',s)
data=[load('pilot')[['Sales','Cost','GP']].values.tolist(),load('attachment').iloc[0].to_dict(),load('cost_cases').iloc[0].to_dict(),load('finance').iloc[-1].NetSales]
s="""<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Enterprise BI | 20 • Strategy review</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#17364a;background:#f1f5f6;font:17px/1.82 Arial,Tahoma,sans-serif}
header{background:#123548;color:white;position:sticky;top:0;z-index:2}nav{max-width:1080px;margin:auto;padding:12px 22px;display:flex;align-items:center;gap:12px}
nav strong{margin-inline-end:auto;letter-spacing:1.6px;font-size:13px}a,button{font:inherit;text-decoration:none;color:white;cursor:pointer;background:transparent;border:0;font-size:15px}
button{border:1px solid #89c6bd;padding:4px 12px;border-radius:6px}main{max-width:1080px;padding:24px 22px 60px;margin:auto}
article,.sim{background:white;padding:25px clamp(17px,5vw,68px);border-radius:12px}
.sim{margin:0 auto 20px;border-top:4px solid #087f79;scroll-margin-top:85px}
h1{font-size:clamp(28px,4vw,47px);line-height:1.45;margin:15px 0}h2{border-top:1px solid #d5e0e5;padding-top:24px;font-size:25px;margin-top:45px;color:#007469;scroll-margin-top:80px}
img{display:block;width:100%;margin:1em auto;border:1px solid #dce5e8;border-radius:8px}table{width:100%;border-collapse:collapse;font-size:15px}th,td{padding:9px 5px;border-bottom:1px solid #dce5e8}th{text-align:left;color:#007469}
li{margin:13px 0}article>p:first-of-type{color:#007469}html[lang=fa] body{font-family:Tahoma,Arial,sans-serif;line-height:2.1}html[lang=fa] .en,html[lang=en] .fa{display:none}
summary{cursor:pointer;font-size:21px;font-weight:bold;color:#007469}section{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.box{padding:16px;background:#eff6f6;border-radius:7px;line-height:1.65}label{display:block;font-size:14px;margin:12px 0}
input{display:block;direction:ltr;accent-color:#057b76;width:100%;margin:6px 0}output{color:#007469;font-weight:bold;display:block;font-size:21px;direction:ltr;text-align:center;padding:8px 0}
small{font-size:14px;display:block;color:#526f7b}#reset{color:#006e68;margin-top:15px}.scroll{overflow:auto}
@media(max-width:750px){section{grid-template-columns:1fr}nav{padding:9px;gap:6px}nav strong{letter-spacing:0;font-size:11px}body{font-size:16px}main{padding:12px 9px}button,a{font-size:13px}h2{font-size:21px}table{min-width:560px}}
@media print{header,.sim{display:none}body{background:white}img,table{break-inside:avoid}h2{break-after:avoid}}
</style>
<header><nav><strong dir="ltr">ENTERPRISE BI &nbsp; / &nbsp; 20</strong><a href="#sim" id="open"><span class="fa">آزمون سناریوها</span><span class="en">Scenarios</span></a><button id="switch"><span class="fa">English</span><span class="en">فارسی</span></button></nav></header>
<main><details id="sim" class="sim"><summary><span class="fa">تغییر فرض‌ها و محاسبهٔ نتیجه</span><span class="en">Explore the assumptions</span></summary>
<p class="fa">هر بخش جداگانه محاسبه می‌شود. ارقام دلاری مربوط به داده‌های تاریخی هستند. تغییر ورودی‌ها فقط نتایج این کادر را به‌روز می‌کند.</p>
<p class="en">Each case uses a separate historical USD base. Changing a slider only updates this panel. The report below retains its original assumptions.</p>
<section><div class="box"><b class="fa">ده دوچرخهٔ منتخب</b><b class="en">Ten reseller bikes</b>
<label><span class="fa">سقف افزایش قیمت</span><span class="en">Price cap</span> <bdi id="pv"></bdi><input type="range" min="0" max="5" step=".5" value="5" id="p"></label>
<label><span class="fa">افت یکسان حجم</span><span class="en">Common unit decline</span> <bdi id="dv"></bdi><input type="range" min="0" max="20" value="10" id="d"></label>
<small class="fa">سود ناخالص حاصل و تغییر نسبت به سبد تاریخی</small><small class="en">Resulting GP and change from recorded GP</small><output id="profit"></output></div>
<div class="box"><b class="fa">پیشنهاد لوازم جانبی</b><b class="en">Accessory offer</b>
<label><span class="fa">افزایش نرخ، واحد درصد</span><span class="en">Lift, percentage points</span> <bdi id="lv"></bdi><input type="range" min="0" max="10" value="3" step=".1" id="l"></label>
<label><span class="fa">هزینهٔ هر سفارش</span><span class="en">Cost per bike order</span> <bdi id="cv"></bdi><input type="range" min="0" max="3" step=".05" value=".50" id="c"></label>
<small class="fa">تغییر سود پس از هزینه، برای ۴٬۰۵۰ سفارش</small><small class="en">Change after offer cost across 4,050 orders</small><output id="offer"></output></div>
<div class="box"><b class="fa">هزینه‌های عملیاتی</b><b class="en">Operating expenses</b>
<label><span class="fa">کاهش هزینهٔ دو بخش</span><span class="en">Cut to both departments</span> <bdi id="rv"></bdi><input type="range" min="0" max="8" value="2" step=".1" id="r"></label>
<small class="fa">صرفه‌جویی و حاشیهٔ سود عملیاتی جدید در دورهٔ سوم با فروش ثابت</small><small class="en">Savings and revised Block 3 operating margin at fixed sales</small><output id="cost"></output></div></section>
<button id="reset"><span class="fa">بازنشانی</span><span class="en">Reset</span></button></details>
<article class="fa" lang="fa" dir="rtl">FA_REPORT</article><article class="en" lang="en" dir="ltr">EN_REPORT</article></main>
<script>
const [skus,a,b,sales]=DATA_VALUE;
const el=id=>document.getElementById(id);
function money(x){return x.toLocaleString('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0})}
function paint(){
 const [p,d,l,c,r]=['p','d','l','c','r'].map(i=>Number(el(i).value));
 for(const k of ['p','d','l','c','r']) el(k+'v').textContent=k==='c'?'$'+c.toFixed(2):el(k).value+(k==='l'?'':'%');
 const gp=skus.reduce((t,[v,cost])=>t+(Math.min(v*(1+p/100),cost/.95)-cost)*(1-d/100),0);
 const diff=gp-skus.reduce((t,s)=>t+s[2],0);
 const offer=a.BikeOrders*(l/100*a.GPperAttachedOrder-c);
 const saving=b.ExpenseBase*r/100;
 el('profit').innerHTML=money(gp)+'<br>Δ '+money(diff);
 el('offer').textContent=money(offer);
 el('cost').innerHTML=money(saving)+'<br>'+((b.OperatingProfit+saving)/sales*100).toFixed(2)+'%';
 for(const [id,val] of [['profit',gp],['offer',offer]]) el(id).style.color=val<0?'#ab3842':'#007469'
}
document.querySelectorAll('input').forEach(e=>e.oninput=paint);
el('reset').onclick=()=>{document.querySelectorAll('input').forEach(e=>e.value=e.defaultValue);paint()};
el('switch').onclick=()=>{const h=document.documentElement;const fa=h.lang==='en';h.lang=fa?'fa':'en';h.dir=fa?'rtl':'ltr';window.scrollTo(0,0)};
el('open').onclick=()=>el('sim').open=true;
paint()
</script></html>"""
s=s.replace('FA_REPORT',sections(fa,'fa')).replace('EN_REPORT',sections(en,'en')).replace('DATA_VALUE',json.dumps(data))
s=s.replace('<table','<div class="scroll"><table').replace('</table>','</table></div>')
(root/'reports/20_strategy.html').write_text(s,encoding='utf-8')
print('Embedded pictures',s.count('data:image/png'),'sections',s.count('<h2'))
