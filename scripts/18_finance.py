"""Rebuild the operating statement from account leaves. """
from pathlib import Path
from decimal import Decimal
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/stage18_inputs'
OUT = ROOT / 'reports/tables'
FX = {6:'AUD', 19:'CAD', 36:'EUR', 100:'USD'}
G = ['currency','block']
KEY = ['period','org','department','account','currency']
COLUMNS = ['trade','intercompany','returns','discounts','standard_cost','cost_variance','opex','other','tax']
SIGNS = [1,1,-1,-1,-1,-1,-1,1,-1]


def save(frame, name):
    frame.to_csv(OUT / ('18_'+name+'.csv'), index=False, float_format='%.6f')


def ticks(value):
    v = Decimal(str(value))*10000
    if not v.is_finite() or v != int(v):
        raise ValueError(f'Invalid posting {value}')
    return int(v)


def mapping(accounts):
    a = accounts.set_index('AccountKey', verify_integrity=True)
    leaves = a.index.difference(a.ParentAccountKey.dropna())
    result = []
    for k in leaves:
        node, sign, path = k, 1, []
        while node != 47 and pd.notna(node):
            if node in path:
                raise ValueError('Cycle in DimAccount')
            path.append(node)
            op = a.at[node,'Operator']
            if op not in ['+','-']:
                break
            sign *= -1 if op=='-' else 1
            node = a.at[node,'ParentAccountKey']
        if node != 47:
            continue
        category = {101:'trade',52:'intercompany',53:'returns',54:'discounts',
                    56:'standard_cost',57:'cost_variance',94:'tax'}.get(k)
        if 58 in path:
            category = 'opex'
        if 88 in path:
            category = 'other'
        if category is None:
            raise ValueError(f'Review account {k}')
        result.append([k,a.at[k,'AccountDescription'],category,sign])
    return pd.DataFrame(result,columns=['account','description','line','income_sign'])


def statement(data, keys, amount='Actual'):
    z = data.copy()
    z['value'] = z[amount]*z.income_sign
    # Sum integer ten-thousandths before converting to display units.
    t = z.groupby(keys+['line']).value.sum().unstack(fill_value=0).reindex(columns=COLUMNS,fill_value=0)
    t = t.mul(SIGNS,axis=1)
    t['net_sales'] = t.trade+t.intercompany-t.returns-t.discounts
    t['cogs'] = t.standard_cost+t.cost_variance
    t['gross_profit'] = t.net_sales-t.cogs
    t['operating_profit'] = t.gross_profit-t.opex
    if amount=='Actual' and 'other' in z.line.values:
        t['net_income'] = t.operating_profit+t.other-t.tax
    else:
        t = t.drop(columns=['other','tax'])
    t = t/10000
    for col in ['cogs','opex','gross_profit','operating_profit','net_income']:
        if col in t:
            t[col+'_pct'] = 100*t[col]/t.net_sales.where(t.net_sales>0)
    return t.reset_index()


def run():
    OUT.mkdir(exist_ok=True,parents=True)
    dim = ROOT/'data/processed/DimAccount.csv.gz'
    a = pd.read_csv(dim if dim.exists() else DATA/'DimAccount.csv.gz')
    m = mapping(a)
    save(m,'account_map')
    file = DATA/'finance.csv'
    x = pd.read_csv(file if file.exists() else DATA/'finance.csv.gz',dtype={'Actual':str,'Budget':str})
    if x.duplicated(KEY).any() or x[KEY+['Actual']].isna().any().any():
        raise ValueError('Missing actuals or duplicate posting keys')
    if not set(x.account).issubset(set(a.AccountKey)-set(a.ParentAccountKey.dropna())):
        raise ValueError('Check for parent account postings')
    x['currency'] = x.currency.map(FX)
    if x.currency.isna().any() or x.groupby('org').currency.nunique().max()!=1:
        raise ValueError('Review currency mapping')
    x['Actual'] = x.Actual.map(ticks)
    x['matched'] = x.Budget.notna()
    x['Budget'] = x.Budget.fillna('0').map(ticks)
    dates = sorted(x.loc[x.account.eq(101),'period'].unique())
    if len(dates)!=36:
        raise ValueError('Review reporting blocks before changing the snapshot')
    x['block'] = np.searchsorted(dates[::12],x.period,side='right')
    x['regular'] = x.period.isin(dates)
    x['posting'] = x.period.map({date:i+1 for i,date in enumerate(dates)}).astype('Int64')
    save(x.groupby(['block','period','regular','posting'],dropna=False).agg(rows=('account','size'),matched=('matched','sum')).reset_index(),'calendar')
    p = x.merge(m,on='account',validate='m:1')
    if p.matched.sum()!=x.matched.sum():
        raise ValueError('Unmapped budget row')
    org = statement(p,G+['org'])
    total = statement(p,G)
    save(total,'statements')
    save(org,'organizations')
    monthly = statement(p[p.regular],G+['posting','period','org'])
    earnings = x[x.account.eq(46)][['org','period','Actual']].copy()
    check = monthly.merge(earnings,on=['org','period'],how='outer',validate='1:1',indicator=True)
    if not check._merge.eq('both').all():
        raise ValueError('Incomplete earnings coverage')
    check = check.sort_values(['org','period'])
    check['reported'] = check.Actual/10000
    check['cumulative'] = check.groupby(['org','block']).net_income.cumsum()
    check['difference'] = (check.cumulative-check.reported).round(4)
    save(check[['currency','org','block','period','net_income','reported','cumulative','difference']],'earnings_check')
    save(statement(p[p.regular],G+['posting','period']),'trend')
    extras = p[~p.regular].copy()
    extras['income_impact'] = extras.Actual*extras.income_sign/10000
    save(extras[KEY+['block','description','income_impact']],'adjustments')
    cost = p[p.line.eq('opex')].copy()
    cost['expense'] = -cost.income_sign*cost.Actual/10000
    for key,name in [('department','departments'),('description','cost_drivers')]:
        t = cost.groupby(G+[key],as_index=False).expense.sum()
        t['share_pct'] = t.expense/t.groupby(G).expense.transform('sum')*100
        save(t,name)
    save(cost.groupby(G+['org','department'],as_index=False).expense.sum(),'department_detail')
    op = p[~p.line.isin(['tax','other'])].copy()
    op['covered'] = op.matched & op.regular
    op['profit_effect'] = op.income_sign*op.Actual/10000
    save(op.groupby(G+['covered'],as_index=False).agg(rows=('account','size'),profit_effect=('profit_effect','sum')),'coverage')
    matched = op[op.covered].copy()
    for keys,name in [(['currency'],'budget'),(['currency','org'],'budget_org')]:
        act = statement(matched,keys)
        bud = statement(matched,keys,'Budget')
        comp = act.merge(bud,on=keys,suffixes=('_actual','_budget'),validate='1:1')
        for col in act.columns.difference(keys):
            comp[col+'_gap'] = comp[col+'_actual']-comp[col+'_budget']
        save(comp,name)
    matched['impact'] = (matched.Actual-matched.Budget)*matched.income_sign/10000
    save(matched.groupby(['currency','description'],as_index=False).impact.sum(),'budget_drivers')
    print(len(x),'actuals,',len(matched),'matched,',len(check),'checks')
    print(check.groupby('currency').difference.agg(['min','max','median']))
    print(total[['currency','block','net_sales','gross_profit','opex','operating_profit','operating_profit_pct','net_income']].to_string(index=False))


if __name__=='__main__':
    run()
    from finance_charts import draw
    draw(ROOT)
