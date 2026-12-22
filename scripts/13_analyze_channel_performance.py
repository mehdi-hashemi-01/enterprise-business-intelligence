"""Set USE_SQL_SERVER to True for the territory analysis."""
from pathlib import Path
from decimal import Decimal
from tempfile import TemporaryDirectory
import hashlib
import numpy as np
import pandas as pd

USE_SQL_SERVER = False
SERVER = r'DESKTOP-3BQLPR5'
DATABASE = 'EnterpriseBI_Portfolio'
ODBC_DRIVER = 'ODBC Driver 18 for SQL Server'
TRUST_SERVER_CERTIFICATE = True
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports' / 'tables'
SNAPSHOT = ROOT / 'data' / 'stage13_inputs'
FILES = ['05_sales_kpis_common_period', '05_sales_kpis_all_time',
         '06_monthly_channel_activity', '06_monthly_sales', '06_comparable_channel_years',
         '08_product_version_performance', '10_customer_rfm', '11_buyer_lifecycle']
CH = 'sales_channel'
CHANNELS = ['Internet', 'Reseller']
C = ['currency_key', 'currency_code']
K = [CH] + C
M = ['extended_amount', 'discount_amount', 'net_sales', 'product_cost', 'gross_profit']
A = ['sales_lines', 'units_sold'] + M
checks = []


def check(label, condition):
    valid = bool(condition)
    checks.append(dict(check=label, status='PASS' if valid else 'FAIL'))
    if not valid:
        raise ValueError('Check failed: ' + label)


def ratio(num, den):
    if isinstance(den, pd.Series):
        return num / den.where(den > 0)
    return num / den if den > 0 else np.nan


def ticks(amount):
    value = Decimal(str(amount)) * 10000
    if not value.is_finite() or value != value.to_integral_value():
        raise ValueError(f'Invalid monetary amount {amount}')
    return int(value)


def reconcile(left, right, keys, columns, label):
    a = left.set_index(keys)[columns].sort_index()
    b = right.set_index(keys)[columns].sort_index()
    check(label + ' keys', a.index.is_unique and b.index.is_unique and a.index.equals(b.index))
    for col in columns:
        if col in M:
            ok = a[col].map(ticks).eq(b[col].map(ticks)).all()
        else:
            ok = a[col].eq(b[col]).all()
        check(label + ' ' + col, ok)


def total(df, keys, columns):
    return df.groupby(keys, as_index=False)[columns].sum().round(4)


def load_inputs():
    paths = [OUT / (f + '.csv') for f in FILES]
    folder = OUT if any(p.exists() for p in paths) else SNAPSHOT
    missing = [f for f in FILES if not (folder / (f + '.csv')).exists()]
    if missing:
        raise FileNotFoundError(f'Missing in {folder}: {missing}. Run the corresponding stages.')
    print('Input folder:', folder)
    return folder, [pd.read_csv(folder / (f + '.csv'), encoding='utf-8-sig') for f in FILES]


def validate(k, full, months, money_months, years, products, buyers, life):
    check('channels', set(k[CH]) == set(CHANNELS))
    check('common period', k.scope_start.eq('2010-12-29').all() and k.scope_end.eq('2013-11-29').all())
    check('single currency per order', k.incomplete_orders.eq(0).all() and full.incomplete_orders.eq(0).all())
    check('order and unit totals', list(full[['sales_lines','order_count','units_sold']].sum()) == [121253,31455,274776])
    check('common totals', list(k[['sales_lines','order_count','units_sold']].sum()) == [113623,28332,267146])
    check('product grain', not products.duplicated(['scope']+K+['product_key']).any())
    check('business SKU category', products.groupby('sku').category.nunique().eq(1).all())
    check('product metadata',not products[['sku','product_key','category']].isna().any().any()
          and products.groupby('product_key').sku.nunique().eq(1).all())
    check('buyer grain', not buyers.duplicated(K+['buyer_key']).any())
    check('buyer history grain', len(life)==19119 and not life.duplicated([CH,'buyer_key']).any())
    check('buyer denominators', life.groupby(CH).size().to_dict()=={'Internet':18484,'Reseller':635})
    check('180 day eligibility', life.repeat_180d.notna().equals(life.repeat_180d_status.eq('ELIGIBLE')))
    check('180 day values', life.repeat_180d.dropna().isin([0,1]).all())
    for name, df in [('common',k),('all',full),('products',products),('buyers',buyers)]:
        check(name+' gross profit', (df.net_sales-df.product_cost-df.gross_profit).abs().lt(.00001).all())
        check(name+' volumes', df.units_sold.gt(0).all() and df.net_sales.ge(0).all())
        check(name+' keys', not df[K].isna().any().any())
    for base in [k, full]:
        scope = base.scope.iloc[0]
        part = products[products.scope == scope]
        reconcile(total(part,K,A),base,K,A,'08 vs 05 '+scope)
    cols = ['sales_lines','order_count','units_sold']
    bc = cols + M[2:]
    reconcile(total(buyers,K,bc),full,K,bc,'10 vs 05')
    reconcile(total(buyers,[CH,'buyer_key'],cols),life,[CH,'buyer_key'],cols,'10 vs 11')
    check('repeat flags', life.order_count.gt(1).eq(life.repeat_buyer).all())
    check('currency codes', full.groupby('currency_key').currency_code.nunique().eq(1).all())
    keys = [CH,'period_start']
    check('monthly grain', not months.duplicated(keys).any() and not money_months.duplicated(K+['period_start']).any())
    mm = money_months[money_months.observation_status=='OBSERVED']
    reconcile(total(mm,K,A+['order_count']),full,K,A+['order_count'],'06 vs 05')
    reconcile(total(mm,keys,cols),months[months.observation_status=='OBSERVED'],keys,cols,'06 monthly')
    check('year grain', not years.duplicated([CH,'base_year','comparison_year']).any())
    check('year comparisons',len(years)==4 and set(zip(years.sales_channel, years.base_year)) ==
          {(ch,y) for ch in CHANNELS for y in [2011,2012]} and years.comparison_year.eq(years.base_year+1).all())
    for row in years.itertuples():
        nums = list(map(int,row.matched_month_numbers.split(';')))
        check(f'{row.sales_channel} {row.base_year} matched set',
              nums == ([1,3,5,7,8,9,10,11,12] if row.base_year==2011 else list(range(1,11))))
        for prefix in ['base','comparison']:
            year = getattr(row,prefix+'_year')
            dates = [f'{year}-{i:02d}-01' for i in nums]
            g = months[(months[CH]==row.sales_channel) & months.period_start.isin(dates)]
            check(f'{row.sales_channel} {row.base_year} {prefix} totals', len(g)==len(nums)
                  and g.shared_bounds_status.eq('WITHIN_BOUNDS').all()
                  and all(g[c].sum()==getattr(row,prefix+'_'+c) for c in cols))


def economics(k):
    k = k.copy()
    k['gross_margin_pct'] = 100*ratio(k.gross_profit,k.net_sales)
    k['discount_rate_pct'] = 100*ratio(k.discount_amount,k.extended_amount)
    k['avg_selling_price'] = k.net_sales/k.units_sold
    k['avg_order_value'] = k.net_sales/k.order_count
    e = k[K+['scope','order_count','units_sold','active_buyers','avg_order_value','avg_selling_price']].copy()
    e['units_per_order'] = k.units_sold/k.order_count
    e['profit_per_unit'] = k.gross_profit/k.units_sold
    e['profit_per_order'] = k.gross_profit/k.order_count
    e['sales_per_buyer'] = k.net_sales/k.active_buyers
    e['profit_per_buyer'] = k.gross_profit/k.active_buyers
    e['orders_per_buyer'] = k.order_count/k.active_buyers
    share = k[K+['scope']].copy()
    share['channels_observed'] = k.groupby(C)[CH].transform('size')
    for col in ['net_sales','gross_profit','units_sold','order_count']:
        parent = k.groupby(C)[col].transform('sum')
        share[col+'_share_pct'] = 100*ratio(k[col],parent)
        check(col+' contribution', np.allclose(share.loc[parent.gt(0)].groupby(C)[col+'_share_pct'].sum(),100))
    check('order identity', np.allclose(e.units_per_order*e.avg_selling_price,e.avg_order_value))
    prof = k[K+['scope','net_sales','product_cost','gross_profit','gross_margin_pct']].copy()
    prof['cost_to_sales_pct'] = 100*ratio(k.product_cost,k.net_sales)
    prof['break_even_net_price'] = k.product_cost/k.units_sold
    prof['sales_gap_to_break_even'] = (-k.gross_profit).clip(lower=0)
    prof['loss_making'] = k.gross_profit < 0
    d = k[K+['scope','extended_amount','discount_amount','net_sales','product_cost','gross_profit','discount_rate_pct']].copy()
    d['recording_residual'] = d.net_sales-d.extended_amount+d.discount_amount
    d['profit_without_discount'] = d.gross_profit+d.discount_amount
    d['margin_without_discount_pct'] = 100*ratio(d.profit_without_discount,d.net_sales+d.discount_amount)
    d['loss_without_discount'] = d.profit_without_discount < 0
    check('sales rounding within line tolerance', (d.recording_residual.abs() <= .0001*k.sales_lines+.00001).all())
    return dict(channel_kpis=k,channel_contribution=share,channel_profitability=prof,
                order_economics=e,discount_impact=d)


def growth(months, money_months, years):
    frames = []
    for i, data in enumerate([months,money_months]):
        keys = K if i else [CH]
        values = ['order_count','units_sold'] + (['net_sales','gross_profit'] if i else [])
        x = data.sort_values(keys+['period_start']).copy()
        x['grain'] = 'currency_month' if i else 'channel_month'
        x['eligible'] = (x.observation_status.eq('OBSERVED') & x.shared_bounds_status.eq('WITHIN_BOUNDS')
                         & x.group_bounds_status.eq('WITHIN_BOUNDS'))
        x['date'] = pd.to_datetime(x.period_start)
        for n, label in [(1,'mom'),(12,'yoy')]:
            prev = x.groupby(keys)[values+['eligible','date']].shift(n)
            ok = x.eligible & prev.eligible.eq(True) & (prev.date + pd.DateOffset(months=n)).eq(x.date)
            for col in values:
                x[col+'_'+label+'_pct'] = (100*ratio(x[col]-prev[col],prev[col])).where(ok)
        frames.append(x)
    annual = years.copy()
    annual['grain'] = 'matched_year'
    annual['eligible'] = annual.comparison_status.eq('AVAILABLE')
    for col in ['units_sold','order_count']:
        annual[col+'_change'] = annual['comparison_'+col] - annual['base_'+col]
        annual[col+'_yoy_pct'] = (100*ratio(annual[col+'_change'],annual['base_'+col])).where(annual.eligible)
    for part in frames:
        fields=[c for c in part if c.endswith(('_mom_pct','_yoy_pct'))]
        check(part.grain.iloc[0]+' no rates outside coverage',part.loc[~part.eligible,fields].isna().all().all())
    return pd.concat(frames+[annual],ignore_index=True,sort=False).drop(columns=['date'])


def product_analysis(p,k):
    mix = total(p,K+['category'],A)
    for col in ['units_sold','net_sales']:
        mix[col+'_share_pct'] = 100*ratio(mix[col],mix.groupby(K)[col].transform('sum'))
    mix['gross_margin_pct'] = 100*ratio(mix.gross_profit,mix.net_sales)
    sku = total(p,K+['sku','category'],A)
    sku['gross_margin_pct'] = 100*ratio(sku.gross_profit,sku.net_sales)
    for col in M:
        sku[col+'_per_unit'] = sku[col]/sku.units_sold
    sku['residual_per_unit'] = (sku.net_sales-sku.extended_amount+sku.discount_amount)/sku.units_sold
    left,right = [sku[sku[CH]==ch].drop(columns=CH) for ch in CHANNELS]
    pairs = left.merge(right,on=C+['sku','category'],how='outer',indicator=True,
                       suffixes=('_internet','_reseller'),validate='one_to_one')
    pairs['coverage'] = pairs.pop('_merge').map({'both':'shared','left_only':'internet_only','right_only':'reseller_only'})
    pairs['margin_gap_pp'] = pairs.gross_margin_pct_internet-pairs.gross_margin_pct_reseller
    pairs['net_price_gap'] = pairs.net_sales_per_unit_internet-pairs.net_sales_per_unit_reseller
    pairs['unit_cost_gap'] = pairs.product_cost_per_unit_internet-pairs.product_cost_per_unit_reseller
    pairs['equal_volume_units'] = pairs[['units_sold_internet','units_sold_reseller']].min(axis=1,skipna=False)
    pairs['equal_volume_profit_gap'] = pairs.equal_volume_units*(pairs.net_price_gap-pairs.unit_cost_gap)
    records = []
    for (key,code), group in pairs.groupby(C):
        common = group[group.coverage=='shared']
        if common.empty:
            continue
        qi,qr = common.units_sold_internet,common.units_sold_reseller
        pi,pr = common.gross_profit_per_unit_internet,common.gross_profit_per_unit_reseller
        # Midpoint allocation is symmetric in channel order.
        avg_q, avg_p = (qi+qr)/2,(pi+pr)/2
        si,sr = qi/qi.sum(),qr/qr.sum()
        volume = (qi.sum()-qr.sum())*((si+sr)*avg_p/2).sum()
        mix_effect = (qi.sum()+qr.sum())/2*((si-sr)*avg_p).sum()
        def effect(name):
            return (avg_q*(common[name+'_internet']-common[name+'_reseller'])).sum()
        row = dict(currency_key=key,currency_code=code,shared_skus=len(common),
                   reseller_profit=group.gross_profit_reseller.sum(),internet_profit=group.gross_profit_internet.sum(),
                   volume_effect=volume, mix_effect=mix_effect,price_effect=effect('extended_amount_per_unit'),
                   discount_effect=-effect('discount_amount_per_unit'),cost_effect=-effect('product_cost_per_unit'),
                   rounding_effect=effect('residual_per_unit'),
                   reseller_only_effect=-group.loc[group.coverage=='reseller_only','gross_profit_reseller'].sum(),
                   internet_only_effect=group.loc[group.coverage=='internet_only','gross_profit_internet'].sum(),
                   equal_volume_profit_gap=common.equal_volume_profit_gap.sum())
        row['profit_gap'] = row['internet_profit']-row['reseller_profit']
        row['unexplained'] = row['profit_gap']-sum(v for c,v in row.items() if c.endswith('_effect'))
        check(f'{code} bridge closes',abs(row['unexplained']) < .00001)
        records.append(row)
    reconcile(total(mix,K,A),k,K,A,'category rollup')
    check('shared SKU bridge available',len(records)==int(k.groupby(C)[CH].nunique().eq(2).sum()))
    check('matched volume check', (pairs.loc[pairs.coverage=='shared','equal_volume_units']>0).all())
    return mix,pairs,pd.DataFrame(records),sku


def behavior(life, buyers):
    rows = []
    for channel, g in life.groupby(CH):
        for days in [30,60,90,180,365]:
            flags = g[f'repeat_{days}d']
            check(f'{channel} {days}d flags',flags.notna().equals(g[f'repeat_{days}d_status'].eq('ELIGIBLE'))
                  and flags.dropna().isin([0,1]).all() and (flags.fillna(0)<=g.repeat_buyer.astype(int)).all())
            rows.append(dict(sales_channel=channel,scope='all_time',horizon_days=days,
                             buyers=len(g),repeat_buyers=g.repeat_buyer.sum(),historical_repeat_pct=100*g.repeat_buyer.mean(),
                             eligible_buyers=flags.count(),second_orders=flags.sum(),repeat_pct=100*flags.mean(),
                             median_days_among_repeaters=g.days_to_second_order.median()))
    profiles = buyers.merge(life[[CH,'buyer_key','repeat_buyer']].rename(columns={'repeat_buyer':'historical_repeater'}),
                            on=[CH,'buyer_key'],validate='many_to_one')
    profiles['buyer_type'] = np.where(profiles.historical_repeater,'repeat','one_order')
    b = profiles.groupby(K+['buyer_type'],as_index=False).agg(
        buyers=('buyer_key','size'),net_sales=('net_sales','sum'),gross_profit=('gross_profit','sum'))
    b['profit_per_buyer'] = b.gross_profit/b.buyers
    b['gross_margin_pct'] = 100*ratio(b.gross_profit,b.net_sales)
    b['scope']='all_time'
    return pd.concat([pd.DataFrame(rows).assign(grain='channel_window'),
                      b.assign(grain='currency_buyer_type')],ignore_index=True)


def concentration(buyers,sku):
    rows = []
    for entity,data,scope in [('buyer',buyers,'all_time'),('sku',sku,'common_period')]:
        for ident,g in data.groupby(K):
            sales = g.net_sales.sort_values(ascending=False)
            portions = sales/sales.sum()
            rows.append(dict(zip(K,ident),scope=scope,entity=entity,members=len(g),
                             top1_pct=100*portions.iloc[0],top5_pct=100*portions.head(5).sum(),
                             top20pct_pct=100*portions.head(int(np.ceil(len(g)*.2))).sum(),
                             hhi=10000*portions.pow(2).sum(),at_least_30=len(g)>=30))
    c = pd.DataFrame(rows)
    check('concentration bounds', (c.top1_pct<=c.top5_pct+1e-8).all() and c.hhi.between(0,10000.0001).all())
    return c


def scenarios(k):
    frames = []
    for label,channel,price,cost,discount,vol in [
            ('Baseline',None,1,1,1,1),('Net price +5%','Reseller',1.05,1,1,1),
            ('Unit cost -5%','Reseller',1,.95,1,1),('Discount amount -25%','Reseller',1,1,.75,1),
            ('Volume +10%','Internet',1,1,1,1.10),('Price +5% and cost -5%','Reseller',1.05,.95,1,1)]:
        g = k.copy() if channel is None else k[k[CH]==channel].copy()
        g['scenario']=label
        g['scenario_units']=vol*g.units_sold
        g['scenario_sales']=vol*(g.net_sales*price+g.discount_amount*(1-discount))
        g['scenario_cost']=vol*g.product_cost*cost
        g['scenario_profit']=g.scenario_sales-g.scenario_cost
        g['profit_change']=g.scenario_profit-g.gross_profit
        g['scenario_margin_pct']=100*ratio(g.scenario_profit,g.scenario_sales)
        frames.append(g[K+['scenario','units_sold','net_sales','product_cost','gross_profit','scenario_units',
                           'scenario_sales','scenario_cost','scenario_profit','profit_change','scenario_margin_pct']])
    out = pd.concat(frames,ignore_index=True)
    check('baseline unchanged',out.loc[out.scenario=='Baseline','profit_change'].abs().lt(.00001).all())
    check('scenario identity',np.allclose(out.scenario_profit,out.scenario_sales-out.scenario_cost))
    return out


def load_sql():
    import pyodbc
    trust = 'yes' if TRUST_SERVER_CERTIFICATE else 'no'
    conn = pyodbc.connect(f'DRIVER={{{ODBC_DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};'
                          f'Trusted_Connection=yes;Encrypt=yes;TrustServerCertificate={trust};',
                          timeout=15,autocommit=True)
    try:
        cur = conn.cursor()
        cur.execute((ROOT/'sql'/'13_channel_performance.sql').read_text(encoding='utf-8'))
        return pd.DataFrame.from_records([tuple(r) for r in cur.fetchall()],columns=[c[0] for c in cur.description])
    finally:
        conn.close()


def territory_analysis(raw,k,full,products,life):
    x=raw.copy()
    order=[CH,'order_number']
    region=['territory_key','sales_country','sales_region']
    check('SQL complete joins',not x.isna().any().any())
    check('SQL order lines',not x.duplicated(order+['line_number']).any())
    check('SQL order headers',x.groupby(order)[['buyer_key','order_date','currency_key']].nunique().eq(1).all().all())
    check('territory mapping', x.groupby('territory_key')[['sales_country','sales_region']].nunique().eq(1).all().all())
    check('SQL positive quantities',x.units_sold.gt(0).all() and x.units_sold.mod(1).eq(0).all())
    x['order_date']=pd.to_datetime(x.order_date)
    x['sales_lines']=1
    x['sku']='SKU:'+x.product_code.str.strip()
    for col in M:
        x[col]=x[col].map(ticks)/10000
    check('SQL line arithmetic',(x.net_sales-x.product_cost-x.gross_profit).abs().lt(.00001).all())
    def aggregate(df,keys):
        return df.groupby(keys,as_index=False).agg(**{c:(c,'sum') for c in A},
            order_count=('order_number','nunique'),active_buyers=('buyer_key','nunique')).round(4)
    reconcile(aggregate(x,K),full,K,A+['order_count','active_buyers'],'SQL all')
    reconcile(aggregate(x,[CH,'buyer_key']),life,[CH,'buyer_key'],['order_count','units_sold','sales_lines'],'SQL buyers')
    common=x[x.order_date.between(k.scope_start.iloc[0],k.scope_end.iloc[0])].copy()
    reconcile(aggregate(common,K),k,K,A+['order_count','active_buyers'],'SQL common')
    reconcile(aggregate(common,K+['sku','product_key']),products,K+['sku','product_key'],A,'SQL product versions')
    common['year']=common.order_date.dt.year
    common['month']=common.order_date.dt.month
    matches=common[common.year.isin([2012,2013]) & common.month.le(10)]
    territory=aggregate(common,K+region)
    territory['gross_margin_pct']=100*ratio(territory.gross_profit,territory.net_sales)
    territory['grain']='territory'
    territory['scope']='common_period'
    accounts=aggregate(common,K+region+['buyer_key']).sort_values(['net_sales','buyer_key'],ascending=[False,True])
    accounts['tier']=np.where(accounts.groupby(K+region).cumcount()<5,'top_five','other')
    tiers=total(accounts,K+region+['tier'],A+['active_buyers'])
    tiers['net_sales_share_pct']=100*ratio(tiers.net_sales,tiers.groupby(K+region).net_sales.transform('sum'))
    tiers['gross_margin_pct']=100*ratio(tiers.gross_profit,tiers.net_sales)
    tiers['scope']='common_period'
    tiers['grain']='account_tier'
    reconcile(total(tiers,K+region,A),territory,K+region,A,'account tiers')
    # A same-territory and same-month comparison keeps only products observed on both sides.
    keys=C+region+['sku','year','month']
    detail=aggregate(matches,K+region+['sku','year','month'])
    pair=detail[detail[CH]=='Internet'].drop(columns=CH).merge(detail[detail[CH]=='Reseller'].drop(columns=CH),
           on=keys,validate='one_to_one',suffixes=('_internet','_reseller'))
    pair['grain']='matched_sku_month'
    pair['scope']='jan_oct_2012_2013'
    for ch in ['internet','reseller']:
        pair['profit_per_unit_'+ch]=pair['gross_profit_'+ch]/pair['units_sold_'+ch]
    pair['matched_units']=pair[['units_sold_internet','units_sold_reseller']].min(axis=1)
    pair['equal_volume_profit_gap']=pair.matched_units*(pair.profit_per_unit_internet-pair.profit_per_unit_reseller)
    # Unit changes pool currencies, while monetary comparisons always retain the currency key.
    changes=[]
    for level in [region,region+['sku']]:
        by=[CH]+level
        units=matches.groupby(by+['year']).units_sold.sum().unstack()
        counts=matches.groupby(by+['year']).month.nunique().unstack()
        u=units.rename(columns={2012:'units_2012',2013:'units_2013'})
        u['observed_change']=units[2013].fillna(0)-units[2012].fillna(0)
        u['both_ten_months']=counts[[2012,2013]].eq(10).all(axis=1)
        u=u.reset_index()
        u['grain']='sku_change' if 'sku' in level else 'territory_change'
        u['scope']='jan_oct_2012_2013'
        if 'sku' in level:
            amounts=u.pivot(index=level,columns=CH,values='observed_change').reindex(columns=CHANNELS)
            present=u.assign(in_both=u.units_2012.notna() & u.units_2013.notna()).groupby(level).in_both.sum()
            flag=(present.eq(2) & amounts.Internet.gt(0) & amounts.Reseller.lt(0)).rename('opposing_change')
            u=u.merge(flag.reset_index(),on=level,validate='many_to_one')
        changes.append(u)
    reconcile(total(changes[1],[CH]+region,['observed_change']),changes[0],[CH]+region,['observed_change'],'SKU unit changes')
    homes=x[[CH,'buyer_key','buyer_country']].drop_duplicates()
    check('one buyer country',not homes.duplicated([CH,'buyer_key']).any())
    histories=life.merge(homes,on=[CH,'buyer_key'],validate='one_to_one')
    co=histories.groupby([CH,'buyer_country','cohort_month'],as_index=False).agg(
        buyers=('buyer_key','size'),eligible_180d=('repeat_180d','count'),repeats_180d=('repeat_180d','sum'))
    co['rate_180d_pct']=100*ratio(co.repeats_180d,co.eligible_180d)
    co['grain']='country_cohort'
    co['scope']='all_time'
    check('cohort coverage', co.buyers.sum()==len(life) and co.eligible_180d.sum()==life.repeat_180d.count())
    return pd.concat([territory,tiers,pair,co]+changes,ignore_index=True,sort=False)


def analyze(data,raw=None):
    k,full,months,monthly,years,products,buyers,life=data
    validate(*data)
    p=products[products.scope=='common_period'].copy()
    reports=economics(k)
    reports['channel_growth']=growth(months,monthly,years)
    mix,pairs,bridge,sku=product_analysis(p,k)
    reports.update(product_mix=mix,shared_products=pairs,profit_decomposition=bridge,
                   customer_behavior=behavior(life,buyers),channel_concentration=concentration(buyers,sku),
                   sensitivity_analysis=scenarios(k))
    if raw is not None:
        reports['geographic_comparison']=territory_analysis(raw,k,full,p,life)
    for name,df in reports.items():
        check(name+' finite',len(df)>0 and not np.isinf(df.select_dtypes('number').to_numpy()).any())
    return reports


def main():
    checks.clear()
    OUT.mkdir(parents=True,exist_ok=True)
    status=OUT/'13_summary.csv'
    status.write_text('validation_status\nRUNNING\n',encoding='utf-8')
    try:
        folder,data=load_inputs()
        reports=analyze(data,load_sql() if USE_SQL_SERVER else None)
        reports['validation']=pd.DataFrame(checks)
        with TemporaryDirectory(dir=OUT) as tmp:
            signature=hashlib.sha256()
            for name in sorted(reports):
                path=Path(tmp)/f'13_{name}.csv'
                frame=reports[name].copy()
                # Use readable precision and preserve the source monetary resolution.
                for col in frame.select_dtypes('float'):
                    frame[col]=frame[col].round(4 if col in M else 8)
                frame.to_csv(path,index=False,encoding='utf-8-sig')
                signature.update(path.name.encode()+path.read_bytes())
            for path in Path(tmp).glob('*.csv'):
                path.replace(OUT/path.name)
            summary=dict(validation_status='PASS',validation_checks=len(checks),failed_checks=0,
                         input_folder=folder.relative_to(ROOT).as_posix(),sql_geography=USE_SQL_SERVER,
                         sales_lines=int(data[0].sales_lines.sum()),units_sold=int(data[0].units_sold.sum()),
                         order_count=int(data[0].order_count.sum()),report_count=len(reports)+1,
                         reports_sha256=signature.hexdigest())
            pd.DataFrame([summary]).to_csv(status,index=False)
        print(f"PASS - {len(checks)} checks. {len(reports)+1} reports in {OUT}")
        if not USE_SQL_SERVER:
            print('CSV mode. Geography skipped. Set USE_SQL_SERVER=True for the full run.')
        print('Next: Run 13_plot_channel_performance.py')
    except Exception as exc:
        pd.DataFrame([dict(validation_status='FAIL',error=str(exc))]).to_csv(status,index=False)
        pd.DataFrame(checks,columns=['check','status']).to_csv(OUT/'13_validation.csv',index=False)
        raise


if __name__=='__main__':
    main()
