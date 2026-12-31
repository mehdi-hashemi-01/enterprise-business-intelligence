"""Reconcile the Stage 19 baseline and create decision tables."""
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports' / 'tables'
OUT.mkdir(exist_ok=True, parents=True)
NAMES = ('Sales Product Territory PricingPilot Buyers Repeat Segment Finance Department '
         'Budget BudgetImpact Quota Inventory InventoryPriority InventoryMonth ForecastQuality').split()


def inputs():
    live = ROOT / 'powerbi' / 'data'
    snapshot = ROOT / 'data' / 'stage20_inputs'
    missing = [n for n in NAMES if not (live / (n + '.csv')).exists()]
    if missing and len(missing) != len(NAMES):
        raise FileNotFoundError('Incomplete Stage 19 model. Restore these CSVs in powerbi/data: ' + ', '.join(missing))
    folder, ext = (snapshot, '.csv.gz') if missing else (live, '.csv')
    print('Reading', folder)
    return {n: pd.read_csv(folder / (n + ext)) for n in NAMES}


def write(name, df):
    df.to_csv(OUT / ('20_' + name + '.csv'), index=False, float_format='%.8f')


def summary(df, keys):
    t = df.groupby(keys, as_index=False).agg(
        Months=('Month', 'nunique'), Orders=('OrderKey', 'nunique'), Buyers=('BuyerKey', 'nunique'),
        Units=('Units', 'sum'), Sales=('NetSales', 'sum'), GP=('GrossProfit', 'sum'),
        Discount=('Discount', 'sum'), Cost=('ProductCost', 'sum'))
    t['MarginPct'] = 100 * t.GP / t.Sales
    t['GPperOrder'] = t.GP / t.Orders
    return t


def compare(df, keys):
    a = summary(df[df.Year == 2012], keys)
    b = summary(df[df.Year == 2013], keys)
    x = a.merge(b, on=keys, how='outer', suffixes=('12', '13'), validate='1:1')
    x['Complete'] = x.Months12.eq(10) & x.Months13.eq(10)
    for k in ['Sales', 'GP', 'MarginPct']:
        x[k + 'Change'] = (x[k + '13'] - x[k + '12']).where(x.Complete)
    x['GrowthPct'] = 100 * x.SalesChange / x.Sales12
    return x


def commercial(d):
    s = d['Sales'].query('CurrencyKey == 100').copy()
    if s.duplicated(['OrderKey', 'Line']).any() or s.isna().any().any():
        raise ValueError('Check order lines and missing fields in Sales.')
    for table, key in [('Product','ProductKey'), ('Territory','TerritoryKey')]:
        s = s.merge(d[table], how='left', on=key, validate='m:1')
    if s[['Category','SKU','Territory']].isna().any().any():
        raise ValueError('Unmatched product or territory.')
    s['Month'] = s.Date.str[:7]
    s['Year'] = s.Date.str[:4].astype(int)
    shared = summary(s, ['Channel'])
    shared['SalesSharePct'] = 100 * shared.Sales / shared.Sales.sum()
    shared['GPSharePct'] = 100 * shared.GP / shared.GP.sum()
    write('channel', shared)
    write('portfolio', summary(s, ['Channel', 'Category']))
    m = s[s.Year.isin([2012, 2013]) & s.Date.str[5:7].le('10')]
    write('growth', compare(m, ['Channel']))
    write('categories', compare(m, ['Channel', 'Category']))
    write('territory', compare(m, ['Channel', 'TerritoryKey', 'Country','Region']))

    # Order-level accessory attachment during the later matched window.
    online = m[(m.Channel == 'Internet') & (m.Year == 2013)]
    bikes = online[online.Category == 'Bikes'][['OrderKey', 'Region']].drop_duplicates()
    acc = online[online.Category == 'Accessories'].groupby('OrderKey').agg(
        AccessoryGP=('GrossProfit','sum'), AccessorySales=('NetSales','sum')).reset_index()
    cart = bikes.merge(acc, how='left', on='OrderKey', validate='1:1')
    cart['Attached'] = cart.AccessoryGP.notna()
    rows = []
    for group, part in [('All',cart), *cart.groupby('Region')]:
        n, k = len(part), int(part.Attached.sum())
        rows.append([group,n,k,n-k,100*k/n,part.AccessorySales.sum(),part.AccessoryGP.sum(),
                     part.AccessoryGP.mean()])
    write('attachment', pd.DataFrame(rows, columns=['Region','BikeOrders','WithAccessories',
          'WithoutAccessories','AttachPct','AccessorySales','AccessoryGP','GPperAttachedOrder']))

    # Rebuild the ten pilot economics from SKU-level sales lines.
    r = s[s.Channel == 'Reseller']
    sku = summary(r, ['SKU','Category'])
    sku['NoDiscountGP'] = sku.GP + sku.Discount
    sku['NeededPricePct'] = -100 * sku.GP / sku.Sales
    write('losses', sku[sku.GP < 0].sort_values('GP'))
    picks = d['PricingPilot'].query('CurrencyKey == 100 and Channel == "Reseller"').copy()
    picks['SKU'] = picks.SKU.str.replace('SKU:', '', regex=False)
    p = picks.merge(sku, how='left', on='SKU', validate='1:1').sort_values('Priority')
    if len(p) != 10 or not (p.GP < 0).all():
        raise ValueError('Expected ten loss-making USD pilot SKUs.')
    p['TrialSales'] = np.minimum(p.Sales * 1.05, p.Cost / .95)
    p['TrialPrice'] = p.TrialSales / p.Units
    p['TrialGP'] = p.TrialSales - p.Cost
    for drop in (0,5,10,20):
        p['Gain'+str(drop)] = p.TrialGP * (1-drop/100) - p.GP
    p['WorstGain'] = p[['Gain0','Gain5','Gain10','Gain20']].min(axis=1)
    if not np.allclose(p.WorstGain, p.MinGain, atol=.01, rtol=0):
        raise ValueError('Pilot economics do not reconcile with Stage 19.')
    write('pilot', p)


def other_domains(d):
    b = d['Buyers'].copy()
    b['RepeatPct'] = b.RepeatBuyers / b.ObservedBuyers * 100
    write('buyers', b)
    w = d['Repeat'].copy()
    w['RepeatPct'] = w.Repeat / w.Eligible * 100
    write('retention', w)
    seg = d['Segment'].query('CurrencyKey == 100').copy()
    seg['MarginPct'] = 100 * seg.GrossProfit / seg.NetSales
    write('segments',seg)
    f = d['Finance'].query('CurrencyKey == 100')
    t = f.groupby('Block')[['NetSales','GrossProfit','OperatingExpenses','OperatingProfit','NetIncome']].sum()
    t['OperatingMarginPct'] = t.OperatingProfit / t.NetSales * 100
    t['NetMarginPct'] = t.NetIncome / t.NetSales * 100
    write('finance', t.reset_index())
    a = d['Department'].query('CurrencyKey == 100').pivot(
        index='DepartmentGroupName', columns='Block', values='Expense')[[2,3]]
    a.columns = ['Block2','Block3']
    a['Change'] = a.Block3 - a.Block2
    a['ContributionPct'] = 100 * a.Change / a.Change.sum()
    write('costs', a.reset_index().sort_values('Change', ascending=False))
    bud = d['Budget'].copy()
    bud['AttainmentPct'] = 100 * bud.ActualProfit / bud.BudgetProfit
    write('budget', bud.merge(d['BudgetImpact'].pivot(index='CurrencyKey',columns='Component',
          values='Impact').reset_index(),on='CurrencyKey',validate='1:1'))
    q = d['Quota'].groupby('CurrencyKey').agg(Groups=('Met','size'),Met=('Met','sum'),
        Actual=('Actual','sum'),Target=('Quota','sum')).reset_index()
    q['ConditionalPct'] = 100 * q.Actual / q.Target
    write('quota',q)
    inv = d['Inventory'].copy()
    priority = d['InventoryPriority'].sort_values('Rank').copy()
    priority['Review'] = (priority.NegativeRecords.cumsum()-priority.NegativeRecords) < .8 * priority.NegativeRecords.sum()
    inv['PriorityKeys'] = priority.Review.sum()
    inv['PriorityRecords'] = priority.loc[priority.Review,'NegativeRecords'].sum()
    inv['PriorityPct'] = 100 * inv.PriorityRecords / inv.NegativeRecords
    inv['LastOutboundMonth'] = d['InventoryMonth'].query('UnitsOut > 0').Month.max()
    write('inventory', inv)
    write('inventory_review', priority[priority.Review])
    write('forecast', d['ForecastQuality'])


if __name__ == '__main__':
    data = inputs()
    commercial(data)
    other_domains(data)
    print('Decision tables written to', OUT)
