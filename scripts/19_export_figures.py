"""Export independently rendered KPI figures (not native Power BI screenshots)."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'powerbi/data'
OUT=ROOT/'assets/figures'
OUT.mkdir(parents=True,exist_ok=True)
NAVY,TEAL,RED,GOLD,GRAY='#17354A','#087F81','#AC4B55','#CA9843','#657D88'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'axes.labelcolor':NAVY,'xtick.color':GRAY,'ytick.color':GRAY,'text.color':NAVY,'axes.edgecolor':'#dce6e9','axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.axisbelow':True})
read=lambda x:pd.read_csv(DATA/(x+'.csv'))
s=read('Sales').query('CurrencyKey==100').merge(read('Product')[['ProductKey','Category']],on='ProductKey').merge(read('Territory')[['TerritoryKey','Territory','Country']],on='TerritoryKey')
s['Month']=s.Date.str[:7]
fig=None
def panel(title,sub,kpis):
    global fig
    fig,axs=plt.subplots(1,2,figsize=(16,9),facecolor='#f4f7f8')
    fig.text(.045,.94,title,fontsize=27,weight='bold')
    fig.text(.047,.885,sub,fontsize=12,color=GRAY)
    for j,(name,value) in enumerate(kpis):
        x=.047+j*.24
        fig.text(x,.78,name,fontsize=12,color=GRAY)
        fig.text(x,.715,value,fontsize=27,weight='bold',color=TEAL)
    fig.subplots_adjust(left=.14,right=.96,bottom=.17,top=.63,wspace=.58)
    for ax in axs:ax.grid(axis='y',alpha=.14);ax.set_facecolor('white')
    return axs
def save(name,note):
    fig.text(.047,.055,note,fontsize=11,color=GRAY)
    fig.savefig(OUT/f'19_{name}.png',dpi=135,facecolor=fig.get_facecolor());plt.close(fig)
def bars(ax,series,title,scale=1):
    series=series.sort_values()
    ax.barh(series.index.astype(str),series/scale,color=[RED if v<0 else NAVY if key=='Reseller' else TEAL for key,v in series.items()])
    ax.tick_params(axis='y',labelsize=10);ax.axvline(0,color=GRAY,lw=.7);ax.set_title(title,loc='left',pad=12,fontsize=13);ax.grid(axis='x',alpha=.16)
def line(ax,df,title,scale=1):
    for i,c in enumerate(df.columns):
        ax.plot(range(len(df)),df[c]/scale,'o-',ms=3,lw=2,label=c,color=[TEAL,NAVY,GOLD,RED][i%4])
    ax.set_xticks(list(range(0,len(df),max(1,len(df)//6))),list(df.index[::max(1,len(df)//6)].astype(str)),rotation=30,ha='right')
    ax.set_title(title,loc='left',pad=12,fontsize=13);ax.legend(frameon=False,fontsize=10)
def main():
    sales=s.NetSales.sum(); profit=s.GrossProfit.sum()
    a,b=panel('Executive business performance','USD [100] · shared sales period · 29 Dec 2010 – 29 Nov 2013',[('Net sales',f'{sales/1e6:.2f}M'),('Product gross profit',f'{profit/1e6:.2f}M'),('Gross margin',f'{profit/sales:.2%}'),('Distinct orders',f'{s.OrderKey.nunique():,}')])
    line(a,s[s.Month.between('2011-01','2013-10')].pivot_table(index='Month',columns='Channel',values='NetSales',aggfunc='sum'),'Monthly net sales (millions)',1e6)
    bars(b,s.groupby('Channel').GrossProfit.sum(),'Gross profit by channel (millions)',1e6)
    save('overview','Complete shared trend months only. Product gross profit excludes operating expenses. Recorded currency, no FX conversion.')
    a,b=panel('Commercial performance','USD [100] · shared recorded sales period',[('Units sold',f'{s.Units.sum():,}'),('Sales per unit',f'{sales/s.Units.sum():,.2f}'),('Profit per order',f'{profit/s.OrderKey.nunique():,.2f}'),('Discount rate',f'{s.Discount.sum()/s.Extended.sum():.2%}')])
    bars(a,s.groupby('Category').NetSales.sum(),'Net sales by category (millions)',1e6);bars(b,s.groupby('Category').GrossProfit.sum(),'Product profit by category (millions)',1e6)
    save('commercial','Order averages use distinct channel order keys; category sales and profit use line-level amounts.')
    q=read('Buyers');r=read('Repeat');p=read('Segment').query('CurrencyKey==100');r['Rate']=r.Repeat/r.Eligible*100
    a,b=panel('Customer performance','Full observed buyer histories · repeat rates across currencies; RFM USD [100]',[('Observed buyers',f'{q.ObservedBuyers.sum():,}'),('Repeat buyers',f'{q.RepeatBuyers.sum():,}'),('Internet repeat',f'{q.iloc[0].RepeatBuyers/q.iloc[0].ObservedBuyers:.2%}'),('Reseller repeat',f'{q.iloc[1].RepeatBuyers/q.iloc[1].ObservedBuyers:.2%}')])
    line(a,r.pivot(index='HorizonDays',columns='Channel',values='Rate'),'Second purchase among eligible buyers (%)');bars(b,p.groupby('Segment').GrossProfit.sum(),'RFM product gross profit (millions)',1e6)
    save('customers','Different follow-up windows have different eligible denominators. Buyer-currency profiles are not unique buyers.')
    a,b=panel('Geographic performance','USD [100] · transaction territory · shared sales window',[('Net sales',f'{sales/1e6:.2f}M'),('Gross profit',f'{profit/1e6:.2f}M'),('Units',f'{s.Units.sum():,}'),('Active channel-buyers',f'{s.BuyerKey.nunique():,}')])
    bars(a,s.groupby('Country').NetSales.sum(),'Net sales by recorded country (millions)',1e6)
    g=s.groupby('Territory')[['GrossProfit','NetSales']].sum();bars(b,g.GrossProfit/g.NetSales*100,'Territory gross margin (%)')
    save('geo','Currency group and geography are separate classifications. No observations do not establish zero demand.')
    f=read('Finance').query('CurrencyKey==100');l=f.query('Block==3');g=f.groupby('Block').sum(numeric_only=True);g['Operating']=g.OperatingProfit/g.NetSales*100;g['Net']=g.NetIncome/g.NetSales*100
    a,b=panel('Financial performance','USD organization currency · Block 3: 28 Dec 2012 – 28 Dec 2013',[('Financial net sales',f'{l.NetSales.sum()/1e6:.2f}M'),('Operating profit',f'{l.OperatingProfit.sum()/1e6:.2f}M'),('Operating margin',f'{l.OperatingProfit.sum()/l.NetSales.sum():.2%}'),('Net income',f'{l.NetIncome.sum()/1e6:.2f}M')])
    line(a,g[['Operating','Net']],'Financial margin by posting block (%)');bars(b,l.set_index('OrganizationName').OperatingProfit,'Block 3 operating profit (millions)',1e6);save('finance','Finance includes intercompany activity before consolidation. Posting blocks are not calendar years.')
    r=read('Budget').query('CurrencyKey==100').iloc[0];im=read('BudgetImpact').query('CurrencyKey==100');q=read('Quota').query('CurrencyKey==100');g=q.groupby('Quarter')[['Actual','Quota']].sum()
    a,b=panel('Budget and targets','USD [100] · matched finance lines · conditional reseller quota scenarios',[('Matched actual profit',f'{r.ActualProfit/1e6:.2f}M'),('Matched budget profit',f'{r.BudgetProfit/1e6:.2f}M'),('Profit variance',f'{r.ProfitGap/1e6:.2f}M'),('Budget attainment',f'{r.ActualProfit/r.BudgetProfit:.2%}')])
    bars(a,im.set_index('Component').Impact,'Signed operating profit impact (thousands)',1e3);line(b,(g.Actual/g.Quota*100).to_frame('Conditional attainment'),'Conditional quota attainment (%)')
    save('budget','Matched budget period: 29 Dec 2010 – 29 Nov 2011. Quota currency is not certified; assumed same currency.')
    r=read('Inventory').iloc[0];m=read('InventoryMonth').tail(24).set_index('Month');p=read('InventoryPriority').nsmallest(10,'Rank')
    a,b=panel('Inventory performance','Snapshot 30 Jun 2014 · independent inventory observation window',[('Positive balances',str(r.PositiveBalances)),('Negative records',f'{r.NegativeRecords:,}'),('Affected keys',str(r.AffectedKeys)),('Median 90-day turns',f'{r.Final90MedianTurns:.2f}')])
    line(a,m[['UnitsIn','UnitsOut']],'Recorded movements (units)');bars(b,p.set_index('ProductKey').NegativeRecords,'Top 10 recurring negative records');save('inventory','Final 90 days contain no outbound units; days of cover undefined. Negative balances are not confirmed stockouts.')
    f=read('Forecast');q=read('ForecastQuality');p=read('PricingPilot').query('CurrencyKey==100').copy()
    p['SKU']=p.SKU.str.replace('SKU:','',regex=False)
    q=q[q.Metric.eq('Units')].set_index('Channel').WAPEPercent
    a,b=panel('Forecasting and pricing','Historical planning forecasts and USD reseller scenarios; not realized results',[('Internet units WAPE',f'{q.loc["Internet"]:.2f}%'),('Reseller units WAPE',f'{q.loc["Reseller"]:.2f}%'),('Pricing test candidates',str(len(p))),('Reach breakeven',str(p.BreakEven.sum()))])
    line(a,f.query('Metric=="Units"').pivot(index='Month',columns='Channel',values='Forecast').rename(index=lambda x:x[:7]),'Historical units forecast');bars(b,p.set_index('SKU').MinGain,'Minimum modeled gain (thousands)',1e3);save('planning','Four held-out months per time series. Different channel cutoff dates; modeled gains do not establish realized profit.')
if __name__=='__main__':main()
