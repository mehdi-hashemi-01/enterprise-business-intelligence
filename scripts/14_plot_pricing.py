"""Run after 14_analyze_pricing.py."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets'/'figures'
OUT.mkdir(parents=True,exist_ok=True)
navy,teal,red,gold='#19354B','#108580','#B74750','#DBA447'
plt.rcParams.update({'font.size':11,'text.color':navy,'axes.labelcolor':navy,
                     'xtick.color':navy,'ytick.color':navy,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.spines.left':False})


def read(name):
    return pd.read_csv(ROOT/'reports'/'tables'/f'14_{name}.csv').query("sales_channel=='Reseller'")


def chart(title,sub):
    fig,ax=plt.subplots(figsize=(12,6))
    fig.subplots_adjust(left=.17,right=.94,bottom=.18,top=.78)
    fig.text(.045,.91,title,fontsize=19,weight='bold')
    fig.text(.045,.84,sub,color='#536D77')
    ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=7)
    return fig,ax


def save(name,note):
    fig.text(.045,.044,note,fontsize=10,color='#536D77')
    fig.savefig(OUT/f'14_{name}.png',dpi=160)
    plt.close(fig)


usd='Reseller   /   USD [100]   /   29 Dec 2010 – 29 Nov 2013'
d=read('loss_priority').query('currency_key==100')
p=read('pilot').query('currency_key==100 and selected').sort_values('priority')
s=read('scenarios').query('currency_key==100 and target_pct==5')
fig,ax=chart('How much loss remains without discounts?', 'Reseller   /   Count of loss-making SKUs by currency key')
r=read('channel_summary')
ax.barh(r.currency_code,r.unresolved_skus,color=red)
ax.barh(r.currency_code,r.loss_skus-r.unresolved_skus,left=r.unresolved_skus,color=teal)
for i,row in enumerate(r.itertuples()):
    ax.text(row.loss_skus+1,i,f'{row.unresolved_skus} of {row.loss_skus} remain',va='center')
ax.set_xlim(0,r.loss_skus.max()*1.32)
save('discount_impact','Red shows persistent losses. Teal shows SKUs reaching break-even at unchanged quantities and costs.')

fig,ax=chart('Which products account for most losses?',usd)
n=int(d.review_80_pct.sum())
ax.plot(d.loss_rank,d.cumulative_loss_pct,lw=3,color=navy)
ax.fill_between(d.loss_rank.to_numpy(),0,d.cumulative_loss_pct.to_numpy(),color=teal,alpha=.09)
ax.axhline(80,color=red,ls='--')
ax.vlines(n,0,80,color=red,ls='--')
ax.text(n+1,69,f'First {n} SKUs',color=red,weight='bold')
ax.set(xlim=(0,len(d)),ylim=(0,105),xlabel='SKU rank by gross loss',ylabel='Cumulative share of gross losses (%)')
save('loss_pareto','Only negative SKU results enter the denominator. Profitable products are excluded.')

fig,ax=chart('How far are current prices below cost?',usd+'   /   Ten largest gross losses')
g=d.head(10)
y=np.arange(len(g))
ax.hlines(y,g.net_unit_price,g.floor_5_pct,color='#B6CCD2',lw=3)
for col,c,label in [('net_unit_price',red,'Recorded'),('floor_0_pct',navy,'Break-even'),('floor_5_pct',teal,'5% margin')]:
    ax.scatter(g[col],y,color=c,s=64,label=label,zorder=3)
ax.set_yticks(y,g.sku.str.slice(4))
ax.invert_yaxis()
ax.set_xlim(0,g.floor_5_pct.max()*1.25)
ax.legend(frameon=False,loc='lower right',bbox_to_anchor=(1.06,-.04),fontsize=9)
ax.grid(axis='x',alpha=.2)
save('price_floors','Weighted unit amounts within each SKU. Check version and account prices before applying a floor.')

fig,ax=chart('How does a price limit change channel margin?',usd+'   /   5% target on each SKU below the floor')
for drop,c in [(0,navy),(10,teal),(20,gold)]:
    g=s[s.affected_volume_drop_pct==drop]
    ax.plot(g.price_limit,g.margin_pct,marker='o',lw=2.5,color=c,label=f'{drop}% drop')
ax.set(ylabel='Channel gross margin (%)',xlabel='Maximum net price increase per SKU')
ax.legend(frameon=False)
ax.grid(axis='y',alpha=.2)
save('scenarios','Volume shocks apply only to repriced SKUs. Dropping low-margin volume can raise the margin while lowering gross profit.')

fig,ax=chart('Which loss-making SKUs merit a pricing test?',usd+'   /   Ten available test slots')
bars=ax.barh(p.sku.str.slice(4),p.min_gain/1000,color=np.where(p.break_even_reached,teal,navy))
ax.invert_yaxis()
ax.bar_label(bars,fmt='%.1f',padding=6)
ax.set_xlim(0,p.min_gain.max()/1000*1.16)
ax.set_xlabel('Minimum modeled gross profit improvement (thousands)')
save('pilot','Net price increases up to 5%. Teal reaches break-even. Navy remains below cost. Volume declines range from 0% to 20%.')
