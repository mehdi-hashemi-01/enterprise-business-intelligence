"""Stage 16. Run in PyCharm. Never infer individual sales by dividing channel totals."""
from pathlib import Path
from decimal import Decimal
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

ROOT=Path(__file__).resolve().parents[1]
SNAP=ROOT/'data/stage16_snapshot'
OUT=ROOT/'reports/stage16_analysis'
FIG=ROOT/'assets/figures'
K=['employee','yr','qtr']
G=['quarter','currency']
CODES={6:'AUD',19:'CAD',36:'EUR',98:'GBP',100:'USD'}
NAVY,TEAL,RED,GREY='#17354c','#087f79','#ae424c','#526b78'
plt.rcParams.update({'text.color':NAVY,'axes.labelcolor':NAVY,'axes.titleweight':'bold',
                     'xtick.color':GREY,'ytick.color':GREY,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})


def check(ok,message):
    if not ok:
        raise ValueError(message)


def tick(value):
    v=Decimal(str(value))*10000
    check(v.is_finite() and v==v.to_integral_value(),f'Invalid four-decimal amount {value}')
    return int(v)


def quarter(df):
    return df.yr.astype(str)+'Q'+df.qtr.astype(str)


def export(df,name):
    df.to_csv(OUT/('16_'+name+'.csv'),index=False,float_format='%.4f')


def sales_detail(a,channel):
    raw=ROOT/'data/processed/FactResellerSales.csv.gz'
    csv=ROOT/'data/stage16_detail/sales.csv'
    if not csv.exists(): csv=SNAP/'sales.csv'
    if raw.exists():
        d=pd.read_csv(raw,usecols=['EmployeeKey','OrderDate','CurrencyKey','SalesAmount'],dtype=str)
        check(not d.isna().any().any(),'Missing sales field')
        date=pd.to_datetime(d.OrderDate)
        d=d.assign(employee=d.EmployeeKey.astype(int),currency=d.CurrencyKey.astype(int),
                   yr=date.dt.year,qtr=date.dt.quarter,ticks=d.SalesAmount.map(tick))
        d=d.groupby(K+['currency'],as_index=False).agg(ticks=('ticks','sum'),sales_lines=('ticks','size'))
    elif csv.exists():
        d=pd.read_csv(csv,dtype=str)
        for c in K+['currency']:
            d[c]=d[c].astype(int)
        d['ticks']=d.actual.map(tick)
    else:
        return None
    d['quarter']=quarter(d)
    keys=K+['currency']
    check(not d.duplicated(keys).any(),'Duplicate employee-quarter currency')
    expected=a.dropna(subset=['currency'])
    check(set(map(tuple,expected[keys].values))==set(map(tuple,d[keys].values)),'Sales keys differ from audit')
    d['sales_lines']=d.sales_lines.astype(int)
    check(d.groupby(G).sales_lines.sum().sort_index().eq(channel.set_index(G).lines.sort_index()).all(),'Line count mismatch')
    actual=d.groupby(G).ticks.sum().sort_index()
    totals=channel.set_index(G).net_sales.map(tick).sort_index()
    check(actual.index.equals(totals.index) and (actual==totals).all(),'Quarterly sales do not reconcile')
    return d[keys+['ticks','sales_lines']]


def finance():
    f=pd.read_csv(SNAP/'budget.csv',dtype={'Actual':str,'Budget':str})
    keys=['period','org','department','account','currency']
    check(not f.duplicated(keys).any(),'Duplicate finance keys')
    b=f.dropna(subset=['Actual','Budget'])[keys+['Actual','Budget']].copy()
    check(len(b)==4846 and len(f)==34563,'Unexpected finance coverage')
    dim=ROOT/'data/processed/DimAccount.csv.gz'
    names=pd.read_csv(dim if dim.exists() else SNAP/'accounts.csv',usecols=['AccountKey','AccountDescription','AccountType','Operator'])
    b=b.merge(names.rename(columns={'AccountKey':'account'}),how='left',on='account',validate='m:1')
    check(b.AccountDescription.notna().all(),'Missing account label')
    x=b.Actual.map(tick)
    y=b.Budget.map(tick)
    b['variance']=(x-y)/10000
    b['variance_pct']=100*(x-y)/y.abs().where(y!=0)
    b['direction']=np.select([x>y,x<y],['Above','Below'],default='Equal')
    b['abs_gap']=b.variance.abs()
    b['code']=b.currency.map(CODES)
    b['zero_budget']=y.eq(0)
    b['basis']='Recorded signs'
    policy=ROOT/'data/stage16_detail/account_policy.csv'
    b['favorable_variance']=np.nan
    if policy.exists():
        p=pd.read_csv(policy)
        p=p[p.approved.eq('YES')].copy()
        if len(p):
            check(not p.account.duplicated().any() and p.sign.isin([1,-1]).all() and p.favorable.isin([1,-1]).all(),'Invalid account policy')
            b['favorable_variance']=b.variance*b.account.map(p.set_index('account').eval('sign * favorable'))
    summary=pd.crosstab(b.code,b.direction).reindex(columns=['Above','Below','Equal'],fill_value=0)
    summary=summary.join(b.groupby('code').agg(matched=('variance','size'),zero_budget=('zero_budget','sum'),median_absolute_gap=('abs_gap','median')))
    check(b.variance_pct.isna().sum()==int(b.zero_budget.sum()),'Zero budget handling')
    export(b.sort_values(['code','abs_gap'],ascending=[True,False]),'budget')
    export(summary.reset_index(),'budget_summary')
    export(b.groupby(['code','account','AccountDescription','AccountType','Operator'],as_index=False).agg(rows=('variance','size'),median_gap=('variance','median'),largest_absolute_gap=('abs_gap','max')),'account_review')
    sales=b[b.account.eq(101)].copy()
    tr=sales.groupby(['code','org','department'],as_index=False).agg(periods=('period','nunique'),actual=('Actual',lambda z:z.map(tick).sum()/10000),budget=('Budget',lambda z:z.map(tick).sum()/10000))
    tr['variance']=tr.actual-tr.budget
    tr['variance_pct']=tr.variance/tr.budget.abs().replace(0,np.nan)*100
    export(tr,'trade_sales')
    return summary


def compute(a,q,c,d):
    check(not q.quota_id.duplicated().any() and not a.duplicated(K+['currency']).any(),'Duplicate input')
    q=q.sort_values(['quota_date','quota_id'])
    versions=q.groupby(K,as_index=False).agg(first_target=('target','first'),target=('target','last'),
        quota_id=('quota_id','last'),version_count=('target','size'))
    check(len(versions)==153 and len(q)==163,'Unexpected version counts')
    versions['revision']=versions.target-versions.first_target
    x=a[K+['currency']].merge(versions,on=K,how='outer',validate='m:1')
    x['quarter']=quarter(x)
    x['n_currency']=x.groupby(K).currency.transform('nunique')
    x=x.merge(c[G+['months']],on=G,how='left',validate='m:1')
    x['status']=np.select([x.target.isna(),x.currency.isna(),x.n_currency.gt(1),x.months.ne(3),x.target.le(0)],
        ['No quota','No sales','Multiple currencies','Incomplete currency period','Invalid target'],default='Scenario')
    x['code']=x.currency.map(CODES)
    if d is not None:
        x=x.merge(d,on=K+['currency'],how='left',validate='1:1')
        x['actual']=x.ticks/10000
        x=x.drop(columns='ticks')
    # One row per employee-quarter for coverage. Keep the currency rows in the detailed audit.
    once=x.drop_duplicates(K)
    check(len(once)==180,'Employee-quarter balance')
    coverage=pd.crosstab(once.quarter,once.status)
    pools=x.dropna(subset=['currency']).groupby(G,as_index=False).agg(
        members=('employee','size'),eligible=('status',lambda v:v.eq('Scenario').sum()),target=('target','sum'))
    pools=pools[pools.members.eq(pools.eligible)].copy()
    pools=pools.merge(c[G+['net_sales']],on=G,validate='1:1').rename(columns={'net_sales':'actual'})
    pools['code']=pools.currency.map(CODES)
    pools['attainment_pct']=100*pools.actual/pools.target
    pools['variance']=pools.actual-pools.target
    pools['basis']='Assumed same currency, active sellers only'
    return x,coverage,pools,versions


def performance(x):
    e=x[x.status.eq('Scenario')].copy()
    e['basis']='Same-currency assumption, latest quota'
    e['variance']=e.actual-e.target
    e['variance_pct']=100*e.variance/e.target
    e['attainment_pct']=100*e.actual/e.target
    e['first_version_pct']=100*e.actual/e.first_target.where(e.first_target.gt(0))
    e['peer_count']=e.groupby(G).employee.transform('size')
    e['rank']=e.groupby(G).attainment_pct.rank(method='dense',ascending=False).where(e.peer_count.gt(1))
    e['met']=e.variance.ge(0)
    t=e.groupby(G+['code'],as_index=False).agg(actual=('actual','sum'),target=('target','sum'),employees=('employee','size'),met=('met','sum'))
    t['variance']=t.actual-t.target
    t['attainment_pct']=100*t.actual/t.target
    t['basis']='Eligible sellers only, assumed same currency'
    m=e.pivot(index=['code','employee'],columns='quarter',values='attainment_pct')
    return e.sort_values(G+['rank']),t,m


def heatmap(m,path,title,subtitle):
    fig,ax=plt.subplots(figsize=(max(9,1.24*len(m.columns)+3),max(3.6,.47*len(m)+2.5)))
    fig.subplots_adjust(left=.16,right=.97,top=1-1.1/fig.get_figheight(),bottom=.78/fig.get_figheight())
    fig.text(.04,1-.16/fig.get_figheight(),title,weight='bold',size=16,va='top')
    fig.text(.04,1-.59/fig.get_figheight(),subtitle,size=10,color=GREY,va='top')
    cmap=matplotlib.colors.LinearSegmentedColormap.from_list('quota',[RED,'#fcf8ef',TEAL])
    cmap.set_bad('#eef2f4')
    ax.imshow(m.values.astype(float),aspect='auto',norm=TwoSlopeNorm(100,50,150),cmap=cmap)
    ax.set_xticks(range(len(m.columns)),m.columns)
    ax.set_yticks(range(len(m)),[' / '.join(map(str,i)) if isinstance(i,tuple) else i for i in m.index])
    for i,row in enumerate(m.values):
        for j,v in enumerate(row):
            ax.text(j,i,'—' if pd.isna(v) else f'{v:.1f}%',ha='center',va='center',weight='bold',color='white' if abs(v-100)>32 else NAVY)
    fig.text(.04,.03,'Red below 100%   /   Teal above 100%   /   Gray unavailable   /   Colors saturate at 50% and 150%',color=GREY,size=9)
    fig.savefig(path,dpi=160)
    plt.close(fig)


def dashboard(t,b,h,detail):
    fig,axes=plt.subplots(2,2,figsize=(14,8))
    fig.subplots_adjust(left=.08,right=.96,top=.81,bottom=.13,wspace=.3,hspace=.6)
    fig.text(.045,.94,'Sales targets and budget review',weight='bold',size=22)
    fig.text(.045,.886,'Single-currency scenarios   /   '+('Eligible employee sales by quarter' if detail else 'Complete active seller groups only')+'   /   Target currency assumed',color=GREY,size=12)
    for ax,code in zip(axes[0],(['USD','CAD'] if detail else ['AUD','CAD'])):
        sample=t[t.code.eq(code)]
        pos=np.arange(len(sample))
        ax.bar(pos-.19,sample.target/1000,.37,label='Quota',color=NAVY)
        ax.bar(pos+.19,sample.actual/1000,.37,label='Net sales',color=TEAL)
        ax.set_xticks(pos,sample.quarter,rotation=35 if len(pos)>4 else 0)
        ax.set_title(code+'   /   Sales and quota in thousands',loc='left')
        ax.legend(ncol=2,frameon=False,fontsize=9,loc='upper right')
        ax.set_ylim(0,1.35*max(sample.target.max(),sample.actual.max())/1000)
    ax=axes[1,0]
    ax.bar(range(len(h)),h.sum(axis=1),color='#dee6e8',label='All groups')
    ax.bar(range(len(h)),h.Scenario,color=TEAL,label='Eligible under assumptions')
    ax.set_xticks(range(len(h)),h.index,rotation=45,ha='right',fontsize=8)
    ax.set_ylim(0,23)
    ax.legend(ncol=2,fontsize=8,frameon=False)
    ax.set_title('Employee-quarter coverage',loc='left')
    ax=axes[1,1]
    base=np.zeros(len(b))
    for col,color in [('Above',TEAL),('Below',NAVY),('Equal','#ccd9de')]:
        size=100*b[col]/b.matched
        ax.barh(b.index,size,left=base,color=color,label=col,height=.52)
        for i,v in enumerate(size):
            if v>7: ax.text(base[i]+v/2,i,f'{v:.1f}%',color='white',ha='center',va='center',weight='bold')
        base+=size.values
    ax.set_xlim(0,100)
    ax.set_ylim(-.6,2)
    ax.legend(ncol=3,fontsize=9,frameon=False)
    ax.set_title('Actual vs budget   /   Share of matched rows',loc='left')
    for ax in axes.flat:
        ax.tick_params(length=0)
        ax.grid(axis='y',alpha=.14)
        ax.set_axisbelow(True)
    fig.text(.05,.024,'Quota scenarios use the latest version. Budget comparisons use recorded signs. Above budget can mean higher costs or higher income.',size=10,color=GREY)
    fig.savefig(OUT/'16_dashboard.png',dpi=150)
    plt.close(fig)


def review(e):
    usd=e[e.code.eq('USD') & e.yr.eq(2013)].copy()
    cohort=usd[usd.groupby('employee').quarter.transform('size').eq(3)]
    y=cohort.groupby('employee',as_index=False).agg(actual=('actual','sum'),target=('target','sum'),met=('met','sum'))
    y['attainment_pct']=100*y.actual/y.target
    y['variance']=y.actual-y.target
    y['rank']=y.attainment_pct.rank(method='dense',ascending=False)
    y['scope']='USD 2013 Q1-Q3, all three quarters, assumed quota currency'
    export(y.sort_values('rank'),'usd_cohort')
    fig,axes=plt.subplots(1,2,figsize=(13,5.6))
    fig.subplots_adjust(left=.085,right=.97,top=.75,bottom=.18,wspace=.31)
    fig.text(.04,.90,'USD reseller performance in 2013',weight='bold',size=20)
    fig.text(.04,.827,'Attainment by employee key   /   Same eight sellers in both panels   /   Assumed USD quotas',color=GREY,size=12)
    for ax,df,title in zip(axes,[usd[usd.qtr.eq(3)],y],['Q3','Q1–Q3 combined']):
        z=df.sort_values('attainment_pct')
        ax.barh(z.employee.astype(str),z.attainment_pct,color=np.where(z.attainment_pct.ge(100),TEAL,NAVY),height=.64)
        ax.axvline(100,color=RED,ls='--',zorder=0,alpha=.75)
        ax.set_xlim(0,132)
        ax.set_title(title,loc='left')
        ax.set_xticks([0,25,50,75,100,125],['0%','25%','50%','75%','100%','125%'])
        for j,v in enumerate(z.attainment_pct):
            ax.text(v+1,j,f'{v:.1f}%',va='center',size=10)
    fig.text(.04,.05,'The dashed line marks quota. Combined attainment divides total sales by total quota. Employee 272 qualified only in Q2.',color=GREY)
    fig.savefig(OUT/'16_ranking.png',dpi=150)
    plt.close(fig)


def run():
    global OUT
    a=pd.read_csv(SNAP/'audit.csv')
    q=pd.read_csv(SNAP/'versions.csv')
    c=pd.read_csv(ROOT/'reports/tables/16_reseller_quarters.csv').rename(columns={'currency_key':'currency'})
    d=sales_detail(a,c)
    mode='employee' if d is not None else 'group'
    OUT=ROOT/'reports/stage16_analysis'/mode
    OUT.mkdir(parents=True,exist_ok=True)
    b=finance()
    x,h,p,v=compute(a,q,c,d)
    export(x,'currency_audit')
    export(v[v.version_count.gt(1)],'quota_revisions')
    export(h.reset_index(),'coverage')
    export(p,'group_scenarios')
    if d is not None:
        e,t,m=performance(x)
        check(len(e)==106 and len(t)==31,'Unexpected scope')
        test=p.merge(t,on=G,validate='1:1')
        check(len(test)==len(p) and np.allclose(test.actual_x,test.actual_y,atol=.00005,rtol=0),'Group tie-out')
        review(e)
        export(e,'performance')
        export(e[e['rank'].notna()],'ranking')
        heatmap(m,OUT/'16_heatmap.png','Employee quota attainment by currency','Scenario only   /   Latest quota in the observed currency   /   Rows show currency and employee key')
    else:
        t=p
        m=t.pivot(index='code',columns='quarter',values='attainment_pct')
        heatmap(m,OUT/'16_heatmap.png','Attainment for active seller groups','Scenario only   /   Two sellers per cell   /   Quotas assumed in the observed currency')
        print('Employee amounts absent. Add data/processed/FactResellerSales.csv.gz to calculate individual results.')
    export(t,'quarters')
    export(m.reset_index(),'matrix')
    dashboard(t,b,h,d is not None)
    if d is not None:
        from stage16_dashboard import render
        render(OUT)
    print('Saved',OUT)
    print(b)
    print(t.to_string(index=False))


if __name__=='__main__':
    run()
