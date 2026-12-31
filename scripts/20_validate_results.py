"""Reference tests for the historical release. A new baseline requires review."""
from pathlib import Path
from runpy import run_path
import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports' / 'tables'
checks = []


def read(name):
    return pd.read_csv(OUT / ('20_' + name + '.csv'))


def test(label, actual, expected=True, tol=.005):
    if isinstance(expected, bool):
        ok = bool(actual) == expected
    else:
        ok = np.isclose(actual, expected, rtol=0, atol=tol)
    checks.append([label,actual,expected,'PASS' if ok else 'FAIL'])


def verify():
    d=run_path(str(ROOT / 'scripts' / '20_business_insights.py'))['inputs']()
    s=d['Sales'].query('CurrencyKey == 100')
    test('USD order lines',len(s),70147)
    test('Shared endpoints', (s.Date.min(),s.Date.max())==('2010-12-29','2013-11-29'))
    test('Unique channel order lines',not s.duplicated(['OrderKey','Line']).any())
    # Four-place recorded amounts. Avoid binary float noise at the one-tick boundary.
    amounts=(s[['NetSales','Extended','Discount']]*10000).round().astype('int64')
    delta=amounts.NetSales-amounts.Extended+amounts.Discount
    test('Sales residual within one tick',delta.abs().max()<=1)
    test('Lines with a rounding residual',delta.ne(0).sum(),234)
    test('Net residual in ten-thousandths of USD',delta.sum(),234)
    test('Product GP identity',np.allclose(s.NetSales-s.ProductCost,s.GrossProfit,atol=.0001,rtol=0))
    for label,col,expected in [('USD net sales','NetSales',71321352.48),('USD product GP','GrossProfit',6140541.27),('Units','Units',173288)]:
        test(label,s[col].sum(),expected)
    test('Distinct orders',s.OrderKey.nunique(),15382)
    for k in ['channel','portfolio']:
        for col,raw in [('Sales','NetSales'),('GP','GrossProfit'),('Units','Units')]:
            test(k+' '+col,read(k)[col].sum(),s[raw].sum())
    g=read('growth').set_index('Channel')
    for y in ['12','13']:
        raw=s[s.Date.str.startswith('20'+y) & s.Date.str[5:7].le('10')]
        for c in g.index:
            r=raw[raw.Channel==c]
            for col,src in [('Sales','NetSales'),('GP','GrossProfit')]:
                test(c+' '+col+' '+y,g.loc[c,col+y],r[src].sum())
        test('Scorecard margin '+y,read('scorecard').iloc[2]['JanOct20'+y],100*raw.GrossProfit.sum()/raw.NetSales.sum())
    test('Reseller category waterfall',read('categories').query('Channel=="Reseller"').GPChange.sum(),g.loc['Reseller','GPChange'])
    test('Profit bridge net change',read('scorecard').iloc[1].Difference,980720.60)
    t=read('territory')
    test('Matched market pairs',t.Complete.sum(),10)
    test('Withhold incomplete comparisons',t.loc[~t.Complete,['SalesChange','GPChange','GrowthPct']].isna().all().all())
    test('Loss-making USD SKUs',len(read('losses')),86)
    test('Negative even at full price',(read('losses').NoDiscountGP<0).sum(),84)
    a=read('attachment').iloc[0]
    test('Basket count',a.BikeOrders,4050)
    test('Accessory baskets',a.WithAccessories,3079)
    test('Basket split',a.WithAccessories+a.WithoutAccessories,a.BikeOrders)
    test('Aggregate regional count',read('attachment').iloc[1:].BikeOrders.sum(),a.BikeOrders)
    b=read('attachment_cases')
    test('Net offer cost',np.allclose(b.AfterOfferCost,b.IncrementalGP-b.OfferCost))
    test('Basket threshold',b.BreakEvenPP.iloc[0],2.107738)
    test('Buyers',read('buyers').ObservedBuyers.sum(),19119)
    test('Repeat bounds',(read('retention').Repeat<=read('retention').Eligible).all())
    test('Repeat base',read('buyers').RepeatBuyers.sum(),7470)
    test('Forecast evaluation',(read('forecast').TestMonths==4).all())
    f=read('finance').set_index('Block')
    test('Operating identity',np.allclose(f.GrossProfit-f.OperatingExpenses,f.OperatingProfit,atol=.01,rtol=0))
    test('Expense bridge',read('costs').Change.sum(),f.loc[3,'OperatingExpenses']-f.loc[2,'OperatingExpenses'])
    test('Block 3 profit',f.loc[3,'OperatingProfit'],6162228.90)
    test('Cost scenario baseline',read('cost_cases').iloc[0].OperatingProfit,f.loc[3,'OperatingProfit'])
    for _,r in read('budget').iterrows():
        test('Budget reconciliation '+str(int(r.CurrencyKey)),r['Net sales']+r['Cost of sales']+r['Operating expenses'],r.ActualProfit-r.BudgetProfit)
    test('Quota groups',read('quota').Groups.sum(),106)
    test('Conditional quota met',read('quota').Met.sum(),35)
    inv=read('inventory').iloc[0]
    test('Priority set minimal',inv.PriorityRecords>=.8*inv.NegativeRecords>inv.PriorityRecords-read('inventory_review').iloc[-1].NegativeRecords)
    test('Negative records',inv.NegativeRecords,3319)
    test('Priority count',inv.PriorityKeys,23)
    test('No final outbound',inv.Final90UnitsOut,0)
    test('Cover undefined',inv.CoverStatus.startswith('Undefined'))
    p=read('pilot')
    test('Break-even by SKU',((p.TrialGP>=0)==p.BreakEven).all())
    test('Number covering cost',sum(p.BreakEven),8)
    test('Minimum gain',p.WorstGain.sum(),466218.63)
    test('Price cap',(p.TrialSales <= p.Sales*1.05+.01).all())
    cases=read('pricing_cases')
    test('Profit after repricing',np.allclose(cases.GP,cases.RecordedGP+cases.Gain,atol=.01,rtol=0))
    for scope,group in [('Top two',p.head(2)),('All ten',p)]:
        x=cases[cases.Scope==scope].set_index('Case')
        for k in [0,5,10,20]:
            test(scope+' gain at '+str(k),x.loc[str(k)+'% drop','Gain'],group['Gain'+str(k)].sum())
        test(scope+' independent minima',x.loc['SKU minima','Gain'],group.WorstGain.sum())
    a=read('actions')
    test('Owners and milestones',len(a)==8 and a.ID.is_unique and not a.isna().any().any())
    test('Evidence links',all((OUT/p).is_file() for p in a.Evidence))
    test('Priority formula',(a.PriorityScore==2*a.Impact-a.Effort).all())
    test('Risk formula',(a.RiskScore==a.Exposure*a.Severity).all())
    for name in ['scorecard','opportunity','profit_bridge','retention','costs','risk_heatmap','pricing_scenarios','impact_effort','roadmap']:
        path=ROOT/'assets'/'figures'/('20_'+name+'.png')
        with Image.open(path) as im:
            test(name+' PNG',im.format=='PNG' and im.size==(2100,1200))
            im.verify()


if __name__ == '__main__':
    verify()
    result=pd.DataFrame(checks,columns=['Check','Actual','Expected','Status'])
    result.to_csv(OUT/'20_validation.csv',index=False)
    bad=result[result.Status!='PASS']
    if not bad.empty:
        print(bad.to_string(index=False))
        raise SystemExit('Validation failed. Review data scope and assumptions before publishing.')
    print(f'PASS: {len(result)} of {len(result)} checks.')
