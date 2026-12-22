"""Use recorded currency groups independently."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports' / 'tables'
OUT.mkdir(parents=True, exist_ok=True)
FILES = ['08_product_version_performance.csv', '13_channel_kpis.csv']
SOURCE = OUT if any((OUT / f).exists() for f in FILES) else ROOT / 'data' / 'stage14_inputs'
if SOURCE == OUT and not (OUT / FILES[0]).exists() and (ROOT / "data/stage13_inputs" / FILES[0]).exists():
    SOURCE = ROOT / "data/stage13_inputs"
K = ['sales_channel', 'currency_key', 'currency_code']
A = ['sales_lines','units_sold','extended_amount','discount_amount','net_sales','product_cost','gross_profit']
checks = []


def check(name, ok):
    if not ok:
        raise ValueError(name)
    checks.append({'test':name, 'status':'PASS'})


def metrics(d):
    x = d.copy()
    q, n, c, disc = x.units_sold, x.net_sales, x.product_cost, x.discount_amount
    # Adding back discounts preserves small source rounding differences.
    base = n + disc
    x['net_unit_price'] = n / q
    x['pre_discount_unit_price'] = base / q
    x['break_even_unit_price'] = c / q
    x['margin_pct'] = 100 * (n-c) / n
    x['discount_pct'] = 100 * disc / base
    x['profit_without_discount'] = base - c
    x['gross_loss'] = (c-n).clip(lower=0)
    x['discount_recoverable'] = np.minimum(disc, x.gross_loss)
    x['loss_after_discount_removal'] = (c-base).clip(lower=0)
    x['status'] = np.select([n>=c, base>=c], ['Nonnegative','Discount sufficient'], default='Below cost before discount')
    for t in [0,5,10]:
        floor = c / (1-t/100)
        x[f'floor_{t}_pct'] = floor / q
        x[f'net_uplift_{t}_pct'] = 100 * (floor/n-1).clip(lower=0)
        x[f'cap_{t}_pct'] = (100*(1-floor/base)).where(base>=floor)
        x[f'feasible_{t}'] = base>=floor
    return x


def simulate(d):
    rows = []
    for key,g in d.groupby(K):
        n,c = g.net_sales,g.product_cost
        for target in [0,5,10]:
            needed = (c/(1-target/100)-n).clip(lower=0)
            for cap in [0,2,5,10,None]:
                increase = needed if cap is None else np.minimum(needed,n*cap/100)
                for drop in ([0] if cap==0 else [0,5,10,20]):
                    retain = np.where(increase>0,1-drop/100,1.)
                    sales = ((n+increase)*retain).sum()
                    profit = sales-(c*retain).sum()
                    rows.append(dict(zip(K,key),target_pct=target,price_limit='Uncapped' if cap is None else f'{cap}%',
                        affected_volume_drop_pct=drop,changed_skus=int((increase>0).sum()),
                        below_target_skus=int((increase+1e-7<needed).sum()),
                        expected_units=(g.units_sold*retain).sum(),net_sales=sales,gross_profit=profit,
                        margin_pct=100*profit/sales,profit_change=profit-g.gross_profit.sum()))
    return pd.DataFrame(rows)


def main():
    print('Inputs',SOURCE)
    v = pd.read_csv(SOURCE / FILES[0])
    k = pd.read_csv((OUT if SOURCE.name == "stage13_inputs" else SOURCE) / FILES[1])
    v = v.loc[v.scope=='common_period'].copy()
    check('common window',len(k)>0 and k.scope_start.eq('2010-12-29').all() and k.scope_end.eq('2013-11-29').all())
    check('complete rows',not v[K+A+['product_key','sku','category']].isna().any().any())
    check('unique versions',not v.duplicated(K+['product_key']).any())
    check('positive amounts', (v[['units_sold','net_sales','product_cost']]>0).all().all() and v.discount_amount.ge(0).all())
    check('sales rounding',((v.extended_amount-v.discount_amount-v.net_sales).abs()<=v.sales_lines*.00011).all())
    check('profit identity',np.allclose(v.net_sales-v.product_cost,v.gross_profit,atol=.0001,rtol=0))
    totals = v.groupby(K)[A].sum()
    ref = k.set_index(K).sort_index()
    check('scope keys',totals.index.equals(ref.index))
    for col in A:
        check(col, np.allclose(totals[col],ref[col],atol=.0001,rtol=0))
    versions = metrics(v)
    versions['version_loss'] = versions.gross_loss
    versions['loss_versions'] = versions.gross_loss.gt(0).astype(int)
    d = metrics(versions.groupby(K+['category','sku'],as_index=False)[A+['version_loss','loss_versions']].sum())
    d['hidden_loss'] = d.version_loss-d.gross_loss
    check('loss split',np.allclose(d.gross_loss,d.discount_recoverable+d.loss_after_discount_removal))
    check('version offsets',d.hidden_loss.min()>-.0001)
    for t in [0,5,10]:
        check(f'floor {t}', np.allclose(d[f'floor_{t}_pct']*(1-t/100),d.break_even_unit_price))
        z=d[d[f'feasible_{t}']]
        check(f'cap {t}',np.allclose(z.pre_discount_unit_price*(1-z[f'cap_{t}_pct']/100),z[f'floor_{t}_pct']))
    d=d.sort_values(K+['gross_loss'],ascending=[True]*3+[False])
    loss=d[d.gross_loss>0].copy()
    loss['loss_rank']=loss.groupby(K).cumcount()+1
    loss['cumulative_loss_pct']=100*loss.groupby(K).gross_loss.cumsum()/loss.groupby(K).gross_loss.transform('sum')
    loss['review_80_pct']=loss.groupby(K).cumulative_loss_pct.shift(fill_value=0)<80
    cols=A+['gross_loss','discount_recoverable','loss_after_discount_removal','version_loss','hidden_loss']
    d['loss_skus']=d.gross_loss.gt(0).astype(int)
    d['unresolved_skus']=d.loss_after_discount_removal.gt(0).astype(int)
    d['sku_count']=1
    def rollup(keys):
        r=d.groupby(keys,as_index=False)[cols+['loss_skus','unresolved_skus','sku_count']].sum()
        r['margin_pct']=100*r.gross_profit/r.net_sales
        return r
    # Equal effort per SKU. Maximize the worst change across uniform volume shocks.
    pilot = loss.copy()
    pilot['trial_price'] = np.minimum(pilot.net_unit_price*1.05, pilot.floor_5_pct)
    trial_gp = (pilot.trial_price-pilot.break_even_unit_price)*pilot.units_sold
    for drop in [0,5,10,20]:
        pilot[f'gain_drop_{drop}'] = trial_gp*(1-drop/100)-pilot.gross_profit
    pilot['min_gain'] = pilot.filter(regex='^gain_drop_').min(axis=1)
    pilot['break_even_reached'] = pilot.trial_price >= pilot.break_even_unit_price
    pilot = pilot.sort_values(['min_gain','sku'],ascending=[False,True])
    pilot['priority'] = pilot.groupby(K).cumcount()+1
    pilot['selected'] = (pilot.priority<=10) & (pilot.min_gain>0)
    check('pilot limit',pilot.groupby(K).selected.sum().le(10).all())
    check('pilot prices',pilot.trial_price.le(pilot.net_unit_price*1.05+1e-7).all())
    grid=simulate(d)
    check('all uncapped targets achieved',grid.loc[grid.price_limit=='Uncapped','below_target_skus'].eq(0).all())
    check('baseline',grid.loc[grid.price_limit=='0%','profit_change'].abs().max()<.0001)
    for name,table in [('sku_pricing',d),('version_pricing',versions),('loss_priority',loss),
                       ('channel_summary',rollup(K)),('category_summary',rollup(K+['category'])),
                       ('pilot',pilot),('scenarios',grid),('validation',pd.DataFrame(checks))]:
        table.to_csv(OUT/f'14_{name}.csv',index=False,encoding='utf-8-sig',float_format='%.10f')
    print(len(d),'SKU groups,',len(checks),'checks passed')


if __name__ == '__main__':
    main()
