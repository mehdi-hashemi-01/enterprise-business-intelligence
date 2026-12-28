"""Create a self-contained offline dashboard from the prepared model tables."""
from pathlib import Path
import pandas as pd
import json

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'powerbi/data'
OUT=ROOT/'powerbi/preview'
OUT.mkdir(parents=True,exist_ok=True)


def read(name):return pd.read_csv(DATA/(name+'.csv'))


def records(frame):return json.loads(frame.to_json(orient='records',double_precision=10))


def build():
    s=read('Sales').merge(read('Currency'),on='CurrencyKey',validate='m:1').merge(read('Product')[['ProductKey','Category']],on='ProductKey',validate='m:1').merge(read('Territory')[['TerritoryKey','Country','Territory']],on='TerritoryKey',validate='m:1')
    s['Month']=s.Date.str[:7]
    def summary(keys,src=s):
        return records(src.groupby(['Currency','Channel']+keys,dropna=False).agg(NetSales=('NetSales','sum'),GrossProfit=('GrossProfit','sum'),Units=('Units','sum'),Orders=('OrderKey','nunique'),Buyers=('BuyerKey','nunique'),Discount=('Discount','sum'),Extended=('Extended','sum')).reset_index())
    data={'sales':summary([]),'month':summary(['Month'],s[s.Month.between('2011-01','2013-10')]),'category':summary(['Category']),'country':summary(['Country']),'territory':summary(['Territory'])}
    # Use matching calendar coverage for the two historical comparison windows.
    data['windows']={}
    for year in (2012,2013):
        sample=s[s.Month.between(f'{year}-01',f'{year}-10')]
        data['windows'][str(year)] = {
            label: summary(keys,sample) for label,keys in
            [('sales',[]),('category',['Category']),('country',['Country']),('territory',['Territory'])]
        }
    cur=read('Currency')
    for name in ['Buyers','Repeat','Segment','Finance','Department','Budget','BudgetImpact','Quota','Inventory','InventoryMonth','InventoryPriority','Forecast','ForecastQuality','PricingPilot','Validation']:
        df=read(name)
        if 'CurrencyKey' in df:df=df.merge(cur,on='CurrencyKey',validate='m:1')
        data[name]=records(df)
    template=(ROOT/'scripts/19_dashboard_template.html').read_text(encoding='utf-8')
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    (OUT/'ExecutiveDashboard.html').write_text(template.replace('/*DATA_PAYLOAD*/',payload),encoding='utf-8')
    print('Offline dashboard generated.')


if __name__=='__main__':build()
