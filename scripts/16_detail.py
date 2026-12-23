"""Run directly in PyCharm with Stage 16 extracts, Stage 02 tables or SQL Server."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from decimal import Decimal, InvalidOperation, localcontext, ROUND_HALF_UP
from contextlib import closing

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/stage16_detail'
OUT=ROOT/'reports/stage16_detail'
USE_SQL_SERVER=False
CONNECTION=r'DRIVER={ODBC Driver 18 for SQL Server};SERVER=DESKTOP-3BQLPR5;DATABASE=EnterpriseBI_Portfolio;Trusted_Connection=yes;Encrypt=yes;TrustServerCertificate=no'
K=['employee','yr','qtr']
F=['period','org','department','account','currency']


def validate(d,keys):
    if d[keys].isna().any().any() or d.duplicated(keys).any():
        raise ValueError('Missing or repeated key '+str(keys))


def ticks(x):
    v=Decimal(str(x))*10000
    if not v.is_finite() or v!=v.to_integral_value():
        raise ValueError('Invalid amount')
    return int(v)


def finance_ticks(series, field):
    # Match the Stage 16 SQL cast to decimal(38,4) before aggregation.
    values = []
    rounded = 0
    with localcontext() as ctx:
        ctx.prec = 38
        for index, raw in series.items():
            try:
                value = Decimal(str(raw).strip())
                if not value.is_finite():
                    raise ValueError
                fixed = value.quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)
                rounded += int(value != fixed)
                values.append(int(fixed * 10000))
            except (InvalidOperation, ValueError, OverflowError) as error:
                raise ValueError(f'{field} at row index {index}: invalid value {raw!r}') from error
    print(f'{field}: {rounded:,} of {len(values):,} amounts rounded to 4 decimal places')
    return pd.Series(values, index=series.index, dtype=object)


def compare(q,s,p):
    validate(q,['quota_id'])
    validate(s,K+['currency'])
    validate(p,K)
    if q[K].isna().any().any() or not q.qtr.isin(range(1,5)).all():
        raise ValueError('Invalid quota period')
    q=q.copy()
    s=s.copy()
    q['target']=q.target.map(ticks)
    s['actual']=s.actual.map(ticks)
    # Keep every version in the audit. Only a specifically approved ID can enter the score.
    versions=q.groupby(K).size().rename('versions').reset_index()
    v=versions.merge(p,on=K,how='outer',validate='1:1').merge(q,on=K+['quota_id'],how='left',validate='1:1')
    s['currency_count']=s.groupby(K).currency.transform('size')
    d=v.merge(s,on=K,how='outer',validate='1:m')
    def score(r):
        if pd.isna(r.versions): return 'NO_QUOTA'
        if pd.isna(r.actual): return 'NO_SALES'
        if r.currency_count!=1: return 'MULTIPLE_CURRENCIES'
        if pd.isna(r.target) or r.approved!='YES': return 'REVIEW_POLICY'
        if r.target<=0: return 'INVALID_TARGET'
        if r.target_currency!=r.currency: return 'CURRENCY_MISMATCH'
        return 'ELIGIBLE'
    d['status']=d.apply(score,axis=1)
    e=d[d.status=='ELIGIBLE'].copy()
    validate(e,K)
    g=['yr','qtr','currency']
    t=e.groupby(g,as_index=False).agg(actual=('actual','sum'),target=('target','sum'),employees=('employee','size'))
    for table in (e,t):
        table['variance']=(table.actual-table.target)/10000
        table['attainment_pct']=100*table.actual/table.target
        table['variance_pct']=table.attainment_pct-100
        for c in ('actual','target'): table[c]=table[c]/10000
    e['rank']=e.groupby(g).attainment_pct.rank(method='dense',ascending=False)
    e['quarter']=e.yr.astype(str)+'Q'+e.qtr.astype(str)
    matrix=e.pivot(index=['currency','employee'],columns='quarter',values='attainment_pct')
    return d[K+['currency','versions','quota_id','status']],e,t,matrix


def budget(f,policy):
    validate(f,F+['scenario'])
    validate(policy,['account'])
    if not policy.sign.isin([-1,1]).all() or not policy.favorable.isin([-1,1]).all():
        raise ValueError('Expected sign and favorable direction of 1 or -1')
    f=f.copy()
    f['amount']=finance_ticks(f['amount'], 'Finance totals').astype('int64')
    b=f.pivot(index=F,columns='scenario',values='amount').reindex(columns=['Actual','Budget']).reset_index()
    b=b.merge(policy,on='account',how='left',validate='m:1')
    b['status']='MATCHED'
    b.loc[b.approved!='YES','status']='REVIEW_ACCOUNT'
    b.loc[b.Actual.isna(),'status']='NO_ACTUAL'
    b.loc[b.Budget.isna(),'status']='NO_BUDGET'
    ok=b.status.eq('MATCHED')
    for col in ['Actual','Budget']:
        b[col]=b[col]/10000
        b[col+'_normalized']=(b[col]*b.sign).where(ok)
    b['variance']=b.Actual_normalized-b.Budget_normalized
    b['variance_pct']=100*b.variance/b.Budget_normalized.abs().replace(0,float('nan'))
    b['favorable_variance']=b.variance*b.favorable
    return b


def processed_inputs():
    folder = ROOT / 'data' / 'processed'
    tables = ['FactSalesQuota', 'FactResellerSales', 'FactFinance', 'DimOrganization', 'DimScenario']
    files = {t: folder / (t + '.csv.gz') for t in tables}
    missing = [p.name for p in files.values() if not p.is_file()]
    if missing:
        missing_csv = [n for n in ('targets.csv','sales.csv','finance.csv') if not (DATA/n).is_file()]
        raise SystemExit(
            f"Detailed analysis skipped. Missing in {DATA}: {', '.join(missing_csv)}.\n"
            f"Missing in {folder}: {', '.join(missing)}.\n"
            "Run scripts/02_prepare_source_tables.py with the original dataset, then rerun 16_detail.py.\n"
            "Alternatively provide the three SQL exports or configure USE_SQL_SERVER=True.\n"
            "For aggregate reports only, run 16_analyze_targets.py."
        )
    print('Reading Stage 02 files from', folder)
    def read(name, columns):
        frame = pd.read_csv(files[name], dtype=str, usecols=columns.split(), encoding='utf-8-sig')
        if frame.empty or frame.isna().any().any():
            raise ValueError(f'Empty table or missing required value in {name}')
        return frame

    q = read('FactSalesQuota', 'SalesQuotaKey EmployeeKey CalendarYear CalendarQuarter Date SalesAmountQuota')
    q = q.rename(columns={'SalesQuotaKey':'quota_id','EmployeeKey':'employee','CalendarYear':'yr',
                          'CalendarQuarter':'qtr','Date':'quota_date','SalesAmountQuota':'target'})
    s = read('FactResellerSales', 'EmployeeKey OrderDate CurrencyKey SalesAmount')
    date = pd.to_datetime(s.OrderDate, errors='raise')
    s = s.rename(columns={'EmployeeKey':'employee','CurrencyKey':'currency'})
    s['yr'], s['qtr'] = date.dt.year, date.dt.quarter
    s['value'] = s.SalesAmount.map(ticks)
    s = s.groupby(K+['currency'],as_index=False).agg(sales_lines=('value','size'),actual=('value','sum'))
    s['actual'] = s.actual.map(lambda x: Decimal(int(x))/10000)

    f = read('FactFinance','Date OrganizationKey DepartmentGroupKey AccountKey ScenarioKey Amount')
    org = read('DimOrganization','OrganizationKey CurrencyKey')
    scenarios = read('DimScenario','ScenarioKey ScenarioName')
    f = f.merge(org,on='OrganizationKey',how='left',validate='m:1')
    f = f.merge(scenarios,on='ScenarioKey',how='left',validate='m:1')
    if f[['CurrencyKey','ScenarioName']].isna().any().any():
        raise ValueError('Unmatched organization or scenario in FactFinance')
    f = f.rename(columns={'OrganizationKey':'org','DepartmentGroupKey':'department','AccountKey':'account',
                          'CurrencyKey':'currency','ScenarioName':'scenario'})
    f['scenario'] = f.scenario.str.strip()
    f = f[f.scenario.isin(['Actual','Budget'])].copy()
    if f.empty:
        raise ValueError('No Actual or Budget records found')
    f['period'] = pd.to_datetime(f.Date,errors='raise').dt.strftime('%Y-%m-%d')
    f['amount'] = finance_ticks(f['Amount'], 'FactFinance.Amount')
    f = f.groupby(F+['scenario'],as_index=False).amount.sum()
    f['amount'] = f.amount.map(lambda x: Decimal(int(x))/10000)
    return q,s,f


def policy(name, columns):
    path = DATA / name
    if not path.exists():
        DATA.mkdir(parents=True,exist_ok=True)
        pd.DataFrame(columns=columns).to_csv(path,index=False,mode='x')
    frame = pd.read_csv(path)
    return frame.loc[frame.approved.eq('YES'),columns].copy()


def load():
    names=['targets','sales','finance']
    if not USE_SQL_SERVER:
        if not all((DATA/(n+'.csv')).is_file() for n in names):
            return processed_inputs()
        print('Reading detailed extracts from', DATA)
        return [pd.read_csv(DATA/(n+'.csv'),dtype=str) for n in names]
    import pyodbc
    result=[]
    with closing(pyodbc.connect(CONNECTION)) as conn:
        for name in names:
            cursor=conn.cursor().execute((ROOT/'sql'/('16_'+name+'.sql')).read_text())
            result.append(pd.DataFrame.from_records(cursor.fetchall(),columns=[c[0] for c in cursor.description]))
    return result


def run():
    q,s,f=load()
    p=policy('quota_policy.csv',K+['quota_id','target_currency','approved'])
    a=policy('account_policy.csv',['account','sign','favorable','approved'])
    for df,cols in [(q,K+['quota_id']),(s,K+['currency']),(p,K+['quota_id','target_currency']),(f,F[1:]),(a,['account'])]:
        for c in cols:
            df[c]=pd.to_numeric(df[c]).astype('int64')
    for col in ('sign','favorable'):
        a[col] = pd.to_numeric(a[col],errors='raise')
    audit,e,t,m=compare(q,s,p)
    b=budget(f,a)
    OUT.mkdir(parents=True,exist_ok=True)
    q.assign(target_currency='',approved='NO').to_csv(OUT/'16_review_targets.csv',index=False)
    f[['account']].drop_duplicates().assign(sign=1,favorable=1,approved='NO').to_csv(OUT/'16_review_accounts.csv',index=False)
    for name,df in [('versions',q),('audit',audit),('performance',e),('quarters',t),('matrix',m.reset_index()),('budget',b)]:
        df.to_csv(OUT/('16_'+name+'.csv'),index=False,float_format='%.4f')
    fig,ax=plt.subplots(figsize=(12,max(4,len(m)*.38+2)),layout='constrained')
    if m.empty:
        ax.axis('off')
        ax.text(.5,.5,'No eligible comparisons. Review the audit and quota policy.',ha='center')
    else:
        im=ax.imshow(m.to_numpy(dtype=float),aspect='auto',cmap='RdYlGn',vmin=50,vmax=150)
        ax.set_xticks(range(len(m.columns)),m.columns,rotation=45)
        ax.set_yticks(range(len(m)),[f'{c} / {i}' for c,i in m.index])
        for i,row in enumerate(m.values):
            for j,value in enumerate(row):
                if pd.notna(value): ax.text(j,i,f'{value:.1f}',ha='center',va='center')
        ax.set_title('Attainment (%) by currency key and employee · blank cells excluded')
        fig.colorbar(im,ax=ax)
    fig.savefig(OUT/'16_matrix.png',dpi=150)
    plt.close(fig)
    print('Reports saved in', OUT)
    print(audit.status.value_counts(),b.status.value_counts(),sep='\n')


if __name__=='__main__':
    run()
