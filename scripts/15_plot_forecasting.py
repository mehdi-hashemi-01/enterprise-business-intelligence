"""Render the Stage 15 reports. Run after 15_sales_forecasting.py."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as dates
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'assets'/'figures'
DEST.mkdir(exist_ok=True,parents=True)
navy,teal,amber,red='#18364c','#008680','#bc7414','#b74652'
plt.rcParams.update({'font.size':10,'text.color':navy,'axes.labelcolor':navy,
                     'xtick.color':navy,'ytick.color':navy,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.spines.left':False})


def load(name):
    df=pd.read_csv(ROOT/'reports'/'tables'/f'15_{name}.csv')
    for col in ['month','origin','period_start']:
        if col in df:
            df[col]=pd.to_datetime(df[col])
    return df


def panel(title,sub):
    fig,axes=plt.subplots(2,2,figsize=(13,8))
    fig.subplots_adjust(left=.08,right=.965,top=.81,bottom=.14,wspace=.22,hspace=.5)
    fig.text(.035,.92,title,weight='bold',fontsize=20)
    fig.text(.035,.865,sub,color='#536D77',fontsize=11)
    return fig,axes


def save(name,note):
    fig.text(.035,.036,note,color='#536D77')
    fig.savefig(DEST/f'15_{name}.png',dpi=160)
    plt.close(fig)


def part(frame):
    return frame[(frame.channel==channel)&(frame.metric==metric)].copy()


def time_axis(ax,n):
    ax.xaxis.set_major_locator(dates.MonthLocator(interval=n))
    ax.xaxis.set_major_formatter(dates.DateFormatter('%b %y'))
    ax.yaxis.set_major_formatter('{x:,.0f}')


d=load('decomposition')
scores=load('metrics').query("split=='Holdout'")
bt=load('backtest').query("split=='Holdout' and horizon==1")
f=load('forecast')
for name,title,sub,note in [
 ('history','Monthly sales and the change in online volume','Latest uninterrupted run of complete months per channel. Shaded months form the final evaluation window.','Blue shows recorded sales. Teal shows the trailing three-month average. Amounts use USD key 100 only.'),
 ('seasonality','Do the data support a yearly cycle?','Estimated additive monthly effects after removing a centered 12-month moving average.','Only one or two detrended observations per calendar month. Treat the pattern as exploratory.'),
 ('comparison','Which methods held up on later months?','One-month-ahead WAPE across four held-out months. Lower is better.','Teal marks the method chosen on the preceding six months by MAE. Gray bars show alternatives.'),
 ('holdout','What did the models miss?','One-step forecasts updated after each completed month. The model choice stays fixed.','Blue shows observations. Teal shows selected forecasts. Gold shows the previous month when it differs from the selection.'),
 ('forecast','Three months beyond each historical cutoff','Historic planning exercise. The selected method is refitted through the last complete month of each channel.','Bands use past absolute errors at each horizon. They have no guaranteed coverage. Partial months are excluded.'),
 ('horizons','How does error change with forecast horizon?','Selected method only. Bars show WAPE on the final four calendar months.','There are just two forecasts at horizon three. Different horizons cover different target months.')]:
    fig,axes=panel(title,sub)
    for i,channel in enumerate(['Internet','Reseller']):
        for j,metric in enumerate(['Units','USD sales']):
            ax=axes[i,j]
            a,b,g,q=map(part,[d,bt,scores,f])
            scale=1 if j==0 else 1000
            ax.set_title(channel+'   /   '+('Units sold' if j==0 else 'Net sales in thousands of USD [100]'),loc='left',weight='bold',fontsize=11)
            ax.grid(axis='y',alpha=.18)
            ax.set_axisbelow(True)
            if name=='history':
                ax.axvspan(b.month.min(),b.month.max(),color=amber,alpha=.12)
                ax.plot(a.month,a.actual/scale,color=navy,lw=1.8)
                ax.plot(a.month,a.mean_3/scale,color=teal,lw=2.4)
                time_axis(ax,6)
            elif name=='seasonality':
                z=a.groupby(a.month.dt.month).seasonal.first()/scale
                ax.bar(z.index,z,color=np.where(z<0,red,teal))
                ax.set_xticks(range(1,13),list('JFMAMJJASOND'))
                ax.axhline(0,color=navy,lw=.7)
            elif name=='comparison':
                z=g[g.horizon==1].sort_values('wape_pct')
                bars=ax.barh(z.model,z.wape_pct,color=np.where(z.selected,teal,'#c5d5de'))
                ax.invert_yaxis()
                ax.set_xlim(0,z.wape_pct.max()*1.25)
                ax.bar_label(bars,fmt='%.1f%%',padding=4)
                ax.tick_params(axis='y',labelsize=9)
                ax.set_xticks([])
                ax.spines['bottom'].set_visible(False)
                fig.subplots_adjust(left=.125,wspace=.38)
            elif name=='holdout':
                z=b[b.selected]
                ax.plot(z.month,z.actual/scale,'o-',color=navy,lw=2)
                if z.model.iloc[0]!='Last month':
                    r=b[b.model=='Last month']
                    ax.plot(r.month,r.prediction/scale,'^:',color=amber)
                ax.plot(z.month,z.prediction/scale,'s--',color=teal,lw=2)
                time_axis(ax,1)
            elif name=='forecast':
                z=a.tail(9)
                ax.plot(z.month,z.actual/scale,'o-',color=navy,lw=2,ms=4)
                ax.fill_between(q.month,q.low.to_numpy()/scale,q.high.to_numpy()/scale,color=teal,alpha=.16)
                ax.plot([z.month.iloc[-1],*q.month],[z.actual.iloc[-1]/scale,*(q.forecast/scale)],'o--',color=teal)
                ax.axvline(z.month.iloc[-1],color=navy,ls=':',alpha=.6)
                time_axis(ax,2)
            else:
                z=g[g.selected]
                bars=ax.bar(['1 month','2 months','3 months'],z.wape_pct,color=[navy,teal,amber],width=.55)
                ax.bar_label(bars,fmt='%.2f%%',padding=3)
                ax.set_ylim(0,27)
    save(name,note)
print('Saved six figures to',DEST)
