"""Regression and reconciliation checks for the packaged AdventureWorksDW snapshot."""
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return pd.read_csv(ROOT/'reports/tables'/('18_'+name+'.csv'))


def same(x,y):
    np.testing.assert_allclose(x,y,atol=.00011,rtol=0)


file=ROOT/'data/stage18_inputs/finance.csv'
f=pd.read_csv(file if file.exists() else ROOT/'data/stage18_inputs/finance.csv.gz')
assert len(f)==34563 and f.Budget.count()==4846
assert f.Budget.eq(0).sum()==18
a=read('earnings_check')
assert len(a)==276 and a.difference.eq(0).all()
assert (a.groupby(['org','block']).size()==12).all()
same(read('adjustments').groupby(['org','period']).income_impact.sum(),0)
s=read('statements').set_index(['currency','block']).sort_index()
assert len(s)==9
same(s.net_sales,s.trade+s.intercompany-s.returns-s.discounts)
same(s.net_income,s.net_sales-s.cogs-s.opex+s.other-s.tax)
same(s.operating_profit_pct,100*s.operating_profit/s.net_sales)
for metric in ['net_income','net_sales','operating_profit','opex']:
    same(s[metric],read('organizations').groupby(['currency','block'])[metric].sum())
for table in ['departments','department_detail','cost_drivers']:
    same(s.opex,read(table).groupby(['currency','block']).expense.sum())
b=read('budget').set_index('currency').sort_index()
assert list(b.index)==['CAD','USD']
same(b.trade_gap,[-651466.32,-1715547])
same(b.operating_profit_gap,b.net_sales_gap-b.cogs_gap-b.opex_gap)
same(b.operating_profit_gap,read('budget_drivers').groupby('currency').impact.sum())
c=read('coverage')
assert c.loc[c.covered,'rows'].sum()==4846
same(s.operating_profit,c.groupby(['currency','block']).profit_effect.sum())
print('PASS | 276 earnings balances, 9 currency blocks, 4,846 matched budget rows')
