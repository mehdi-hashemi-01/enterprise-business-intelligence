"""Run directly in PyCharm. Forecast historical recorded sales from Stage 06."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports' / 'tables'
OUT.mkdir(exist_ok=True, parents=True)
FILES = ['06_monthly_channel_activity.csv','06_monthly_sales.csv']
SRC = OUT if any((OUT / f).exists() for f in FILES) else ROOT / 'data' / 'stage15_inputs'
H = 3
TEST = 4
DEV = 6
checks = []


def check(label, condition):
    if not condition:
        raise ValueError(label)
    checks.append(dict(check=label,status='PASS'))


def forecast(y):
    # Every estimator reads only the observations at this origin.
    out = {'Last month':np.repeat(y[-1],H),
           'Mean 3':np.repeat(y[-3:].mean(),H),
           'Mean 6':np.repeat(y[-6:].mean(),H),
           'Last year':y[-12:-12+H]}
    # Select smoothing strength by past one-step squared error.
    alpha = np.arange(1,20)/20
    levels = np.full(len(alpha),y[0],dtype=float)
    errors = np.zeros(len(alpha))
    for v in y[1:]:
        errors += (v-levels)**2
        levels += alpha*(v-levels)
    out['Exp smoothing'] = np.repeat(levels[errors.argmin()],H)
    # Seasonal AR(1) with intercept, conditional least squares and bounded slope.
    x,z = y[:-12],y[12:]
    dx = x-x.mean()
    phi = np.clip(dx@(z-z.mean())/(dx@dx),-.98,.98) if dx@dx else 0.
    out['Seasonal AR'] = np.maximum(0,z.mean()+phi*(out['Last year']-x.mean()))
    return out


def evaluate(g):
    e = g.prediction-g.actual
    return dict(n=len(g),mae=e.abs().mean(),rmse=np.sqrt((e**2).mean()),
                wape_pct=100*e.abs().sum()/g.actual.sum(),bias=e.mean())


def run():
    activity, money = [pd.read_csv(SRC/f,parse_dates=['period_start']) for f in FILES]
    keys=['sales_channel','period_start']
    check('unique activity months',not activity.duplicated(keys).any())
    check('unique currency groups',not money.duplicated(keys+['currency_key']).any())
    check('both channels',set(activity.sales_channel)=={'Internet','Reseller'})
    check('monthly unit reconciliation',np.allclose(activity.set_index(keys).units_sold.sort_index(),
          money.groupby(keys).units_sold.sum(min_count=1).sort_index(),equal_nan=True))
    usd=money.loc[money.currency_key.eq(100)]
    check('USD key',usd.currency_code.eq('USD').all())
    full=activity.merge(usd[keys+['net_sales']],on=keys,how='left',validate='one_to_one')
    histories,rows,future,decisions,scores,components=[],[],[],[],[],[]
    for channel,data in full.groupby('sales_channel'):
        data=data.sort_values('period_start')
        for metric,col in [('Units','units_sold'),('USD sales','net_sales')]:
            base=dict(channel=channel,metric=metric)
            label=channel+' '+metric+' '
            a=data[['period_start','channel_bounds_status','observed_order_days',col]].copy()
            a=a.rename(columns={col:'value'}).assign(**base)
            a['status']=a.channel_bounds_status
            inside=a.channel_bounds_status.eq('WITHIN_BOUNDS')
            a.loc[inside & a.value.isna(),'status']='GAP'
            a.loc[inside & a.value.notna(),'status']='EARLY_SEGMENT'
            last_gap=a.loc[a.status.eq('GAP'),'period_start'].max()
            use=inside & a.value.notna()
            if pd.notna(last_gap):
                use &= a.period_start.gt(last_gap)
            a.loc[use,'status']='USED'
            histories.append(a)
            t=pd.DatetimeIndex(a.loc[use,'period_start'])
            y=a.loc[use,'value'].to_numpy(float)
            n=len(y)
            cut=n-TEST
            start=cut-DEV
            check(label+'continuous months',t.equals(pd.date_range(t[0],t[-1],freq='MS')))
            check(label+'training length',start>=18)
            check(label+'positive observations',np.isfinite(y).all() and min(y)>0)
            # Retrospective additive decomposition. Never used in model fitting.
            series=pd.Series(y,index=t)
            trend=series.rolling(12,center=True).mean().rolling(2).mean().shift(-1)
            raw=(series-trend).groupby(t.month).mean()
            seasonal=pd.Series(raw.loc[t.month].to_numpy()-raw.mean(),index=t)
            components.append(pd.DataFrame(dict(**base,month=t,actual=y,trend=trend,
                seasonal=seasonal,residual=series-trend-seasonal,mean_3=series.rolling(3).mean())))
            records=[]
            for i in range(start,n):
                split='Selection' if i<cut else 'Holdout'
                stop=cut if i<cut else n
                for model,pred in forecast(y[:i]).items():
                    for h in range(1,min(H,stop-i)+1):
                        records.append(dict(**base,split=split,model=model,train_n=i,origin=t[i-1],
                            horizon=h,month=t[i+h-1],actual=y[i+h-1],prediction=pred[h-1]))
            b=pd.DataFrame(records)
            dev=b.query("split=='Selection' and horizon==1")
            best=min(dev.model.unique(),key=lambda m:evaluate(dev[dev.model==m])['mae'])
            b['selected']=b.model.eq(best)
            b['error']=b.prediction-b.actual
            rows.append(b)
            check(label+'no overlap',dev.month.max()<b.loc[b.split.eq('Holdout'),'month'].min())
            check(label+'strict chronology',(b.origin<b.month).all())
            check(label+'same origins',b.groupby(['split','horizon','month']).model.nunique().eq(6).all())
            check(label+'finite predictions',np.isfinite(b.prediction).all() and b.prediction.ge(0).all())
            for (split,m,h),g in b.groupby(['split','model','horizon']):
                scores.append(dict(**base,split=split,model=m,horizon=h,selected=m==best,**evaluate(g)))
            test=b.query("split=='Holdout' and horizon==1")
            result=evaluate(test[test.selected])
            naive=evaluate(test[test.model=='Last month'])
            decisions.append(dict(**base,first_month=t[0],last_month=t[-1],months=n,
                first_test=t[cut],model=best,**result,naive_mae=naive['mae'],
                skill_pct=100*(1-result['mae']/naive['mae']) if naive['mae'] else np.nan))
            for h,v in enumerate(forecast(y)[best],1):
                errors=b.loc[b.selected & b.horizon.eq(h),'error'].abs()
                width=np.quantile(errors,.8,method='higher')
                future.append(dict(**base,origin=t[-1],month=t[-1]+pd.offsets.MonthBegin(h),
                    horizon=h,model=best,forecast=v,naive=y[-1],error_count=len(errors),
                    error_p80=width,low=max(0,v-width),high=v+width))
    f=pd.DataFrame(future)
    check('forecast rows',len(f)==4*H and not f.duplicated(['channel','metric','month']).any())
    check('range order',((f.low<=f.forecast)&(f.forecast<=f.high)&(f.low>=0)).all())
    for name,df in [('coverage',pd.concat(histories)),('decomposition',pd.concat(components)),
                    ('backtest',pd.concat(rows)),('metrics',pd.DataFrame(scores)),
                    ('selection',pd.DataFrame(decisions)),('forecast',f),('validation',pd.DataFrame(checks))]:
        df.to_csv(OUT/f'15_{name}.csv',index=False,encoding='utf-8-sig',float_format='%.6f')
    print(SRC,len(checks),'checks passed')
    print(pd.DataFrame(decisions).round(2).to_string(index=False))


if __name__=='__main__':
    run()
