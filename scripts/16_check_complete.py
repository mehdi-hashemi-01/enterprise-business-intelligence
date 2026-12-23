"""Regression checks for the supplied Stage 16 snapshot."""
from pathlib import Path
import pandas as pd
import numpy as np

root=Path(__file__).resolve().parents[1]
folder=root/'reports/stage16_analysis/employee'
def read(key):
    return pd.read_csv(folder/('16_'+key+'.csv'))

e=read('performance')
q=read('quarters')
b=read('budget')
r=read('ranking')
a=read('currency_audit')
assert len(a.drop_duplicates(['employee','quarter']))==180 and a.sales_lines.sum()==60855
assert len(e)==106 and e.met.sum()==35 and e.employee.nunique()==15
assert e.n_currency.eq(1).all() and e.months.eq(3).all() and e.target.gt(0).all()
assert not e.duplicated(['employee','quarter']).any()
assert len(q)==31 and q.employees.sum()==106 and q.met.sum()==35
assert np.allclose(q.attainment_pct,100*q.actual/q.target,atol=.000051,rtol=0)
assert len(r)==96 and r.peer_count.gt(1).all()
assert (r['rank']==r.groupby(['quarter','currency']).attainment_pct.rank(method='dense',ascending=False)).all()
assert len(b)==4846 and b.variance_pct.isna().sum()==18 and b.account.nunique()==28
assert np.allclose(b.variance,b.Actual-b.Budget)
assert b.AccountDescription.notna().all()
assert read('trade_sales').variance.lt(0).all()
assert read('usd_cohort').iloc[0].employee==289
assert read('matrix').set_index(['code','employee']).count().sum()==106
assert '__DATA__' not in (folder/'16_dashboard.html').read_text(encoding='utf-8')
print('Stage 16 results verified')
