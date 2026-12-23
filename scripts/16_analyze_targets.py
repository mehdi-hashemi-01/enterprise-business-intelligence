"""Run directly in PyCharm. Default mode uses the bundled project exports."""
from pathlib import Path
from decimal import Decimal
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/tables'
FIG = ROOT / 'assets/figures'
DATA = ROOT / 'data/stage16_inputs'
NAVY, TEAL, RED = '#18364b', '#108381', '#b74950'


def require(ok, label):
    if not ok:
        raise ValueError(label)


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    files = ['05_quota_readiness.csv','05_finance_readiness.csv','06_monthly_sales.csv']
    base = OUT if all((OUT/f).exists() for f in files) else DATA
    q, f, s = [pd.read_csv(base/file) for file in files]
    q.index = q.calendar_year.astype(str)+'Q'+q.calendar_quarter.astype(str)
    s = s.query("sales_channel=='Reseller' and observation_status=='OBSERVED'").copy()
    s['quarter'] = pd.to_datetime(s.period_start).dt.to_period('Q').astype(str)
    require(q.index.is_unique and not s.duplicated(['period_start','currency_key']).any(),'Duplicate input')
    require((q.employee_quarter_groups == q.groups_with_sales+q.groups_without_observed_sales).all(),'Group balance')
    require((q.quota_records == q.unique_quota_groups+q.repeated_quota_records).all(),'Version balance')
    require(s.sales_lines.sum()==60855 and q.quota_records.sum()==163 and f.finance_records.sum()==39409,'Project snapshot totals')
    a = s.groupby(['quarter','currency_key','currency_code']).agg(months=('period_start','nunique'),
         lines=('sales_lines','sum'),units=('units_sold','sum'),net_sales=('net_sales',lambda x:sum(Decimal(str(v)) for v in x))).reset_index()
    a.to_csv(OUT/'16_reseller_quarters.csv',index=False)
    q = q.reindex(pd.period_range(s.quarter.min(),s.quarter.max(),freq='Q').astype(str))
    q.index.name='quarter'
    q['observed_months']=s.groupby('quarter').period_start.nunique()
    q['currency_groups']=a.groupby('quarter').size()
    q['activity_match_pct']=(100*q.groups_with_sales/q.employee_quarter_groups).round(2)
    q['review']='Confirm basis'
    q.loc[q.observed_months.lt(3),'review']='Sparse activity'
    q.loc[q.repeated_groups.gt(0),'review']='Multiple targets'
    q.loc[q.employee_quarter_groups.isna(),'review']='No target'
    q.to_csv(OUT/'16_quota_coverage.csv')
    keys=['organization_currency_key','organization_currency_code']
    def scenario(name):
        return f[f.scenario_name==name].set_index(keys)[['finance_records','first_date','last_date']].add_prefix(name+'_')
    b=scenario('Actual').join(scenario('Budget'),how='outer',validate='1:1')
    b['start']=b.apply(lambda r:max(r.Actual_first_date,r.Budget_first_date) if pd.notna(r.Budget_first_date) and pd.notna(r.Actual_first_date) else None,axis=1)
    b['end']=b.apply(lambda r:min(r.Actual_last_date,r.Budget_last_date) if pd.notna(r.Budget_last_date) and pd.notna(r.Actual_last_date) else None,axis=1)
    b['overlap']=b.start.notna() & (b.start.fillna('z')<=b.end.fillna(''))
    b.to_csv(OUT/'16_budget_coverage.csv')
    fig,ax=plt.subplots(2,2,figsize=(14,8),layout='constrained')
    fig.suptitle('Reseller targets and finance budget coverage',fontsize=21,color=NAVY,weight='bold')
    x,y,z,w=ax.flat
    x.bar(q.index,q.unique_groups_with_sales,color=TEAL,label='Single target with sales')
    x.bar(q.index,q.groups_with_sales-q.unique_groups_with_sales,bottom=q.unique_groups_with_sales,color=NAVY,label='Repeated with sales')
    x.bar(q.index,q.groups_without_observed_sales,bottom=q.groups_with_sales,color=RED,label='No sales observed')
    x.set_title('Employee-quarter groups by match status')
    x.legend(fontsize=8,loc='upper left',ncol=2)
    x.set_ylim(0,23)
    y.bar(q.index,q.observed_months,color=[TEAL if n==3 else RED for n in q.observed_months])
    y.set_title('Months with recorded reseller activity')
    y.set_yticks([0,1,2,3])
    z.bar(q.index,a[a.currency_code=='USD'].set_index('quarter').net_sales.astype(float).reindex(q.index)/1e6,color=NAVY)
    z.set_title('Recorded reseller net sales · USD millions · all sellers')
    b=b.reset_index()
    w.bar(b.organization_currency_code,b.Actual_finance_records,color=NAVY,label='Actual')
    w.bar(b.organization_currency_code,b.Budget_finance_records,color=TEAL,label='Budget',width=.42)
    w.legend()
    w.set_title('Finance rows by organization currency')
    for p in ax.flat:
        p.spines[['top','right','left']].set_visible(False)
        p.tick_params(axis='x',rotation=45 if p!=w else 0)
        p.grid(axis='y',alpha=.15)
        p.set_axisbelow(True)
    fig.supxlabel('No quota in 2011 Q2 or 2013 Q4. Boundary quarters are partial. Activity matching does not measure attainment.',fontsize=11)
    fig.savefig(FIG/'16_coverage.png',dpi=150)
    plt.close(fig)
    print(q[['observed_months','unique_groups_with_sales','review']])
    print(a.query("quarter.str.startswith('2013') and currency_code=='USD'",engine='python'))


if __name__=='__main__':
    run()
