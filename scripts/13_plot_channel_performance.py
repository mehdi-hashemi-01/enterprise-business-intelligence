"""Generate PNGs from validated Stage 13 tables. Run directly in PyCharm."""
from pathlib import Path
import hashlib
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, StrMethodFormatter
from matplotlib.patches import Patch

ROOT=Path(__file__).resolve().parents[1]
TABLES=ROOT/'reports'/'tables'
FIGS=ROOT/'assets'/'figures'
CHANNELS=['Internet','Reseller']
TEAL,NAVY,RED,GOLD,GREY='#108381','#19364D','#B0474F','#CB913B','#546B76'
COLORS=[TEAL,NAVY]
BASE='USD [100]  /  29 Dec 2010 – 29 Nov 2013  /  Recorded amounts, no currency conversion'
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.spines.left':False,'axes.edgecolor':'#C3D0D5','text.color':NAVY,
                     'xtick.color':GREY,'ytick.color':GREY,'axes.labelcolor':GREY,
                     'axes.titleweight':'bold','axes.titlecolor':NAVY,'axes.axisbelow':True})


def load_reports():
    meta=pd.read_csv(TABLES/'13_summary.csv').iloc[0]
    if meta.validation_status!='PASS':
        raise ValueError('Run the analysis successfully before plotting.')
    sql=str(meta.sql_geography)=='True'
    names=['channel_kpis','channel_contribution','channel_profitability','order_economics',
           'channel_growth','product_mix','shared_products','profit_decomposition','discount_impact',
           'customer_behavior','channel_concentration','sensitivity_analysis','validation']
    if sql:
        names.append('geographic_comparison')
    digest=hashlib.sha256()
    data={}
    for name in sorted(names):
        path=TABLES/f'13_{name}.csv'
        digest.update(path.name.encode()+path.read_bytes())
        data[name]=pd.read_csv(path,low_memory=False)
    checks=data['validation']
    if (digest.hexdigest()!=meta.reports_sha256 or len(checks)!=meta.validation_checks
            or not checks.status.eq('PASS').all() or len(data)+1!=meta.report_count):
        raise ValueError('Report set changed. Rerun 13_analyze_channel_performance.py.')
    return data


def canvas(title,sub=BASE,n=1,height=5.8,left=.12,bottom=.18,top=.75):
    fig,axes=plt.subplots(1,n,figsize=(13,height),squeeze=False)
    fig.subplots_adjust(left=left,right=.955,bottom=bottom,top=top,wspace=.36)
    fig.text(.045,.94,title,fontsize=20,fontweight='bold',va='top')
    fig.text(.046,.855,sub,fontsize=11,color=GREY,va='top')
    for ax in axes[0]:
        ax.grid(axis='y',color='#E5ECEF')
        ax.tick_params(length=0,pad=7)
    return fig,axes[0]


def save(fig,name,note):
    fig.text(.045,.042,note,fontsize=10,color=GREY)
    fig.savefig(FIGS/f'13_{name}.png',dpi=165,bbox_inches='tight',pad_inches=.22)
    plt.close(fig)


def usd(df):
    return df[df.currency_key.eq(100)].copy()


def legend(ax):
    ax.legend(loc='upper right',frameon=False,ncol=2)


def main():
    data=load_reports()
    FIGS.mkdir(exist_ok=True,parents=True)
    k=usd(data['channel_kpis']).set_index('sales_channel').loc[CHANNELS]
    orders=usd(data['order_economics']).set_index('sales_channel').loc[CHANNELS]
    for name,title,source,metrics,note in [
            ('channel_kpis','Channel scale and gross profit',k,
             [('net_sales','Net sales (millions)',1e6),('gross_profit','Gross profit (millions)',1e6),
              ('gross_margin_pct','Gross margin (%)',1)],
             'Each panel has its own scale. Gross profit deducts product costs only.'),
            ('order_economics','What does one order contribute?',orders,
             [('units_per_order','Units per order',1),('avg_order_value','Net sales per order',1),
              ('profit_per_order','Profit per order',1)],
             'Order averages use distinct orders within each channel and currency key.')]:
        fig,axes=canvas(title,n=3,left=.075)
        for ax,(col,label,scale) in zip(axes,metrics):
            bars=ax.bar(CHANNELS,source[col]/scale,color=COLORS,width=.62)
            ax.bar_label(bars,labels=[f'{v/scale:,.2f}' for v in source[col]],padding=5)
            ax.set_title(label,pad=12)
            ax.margins(y=.23)
            ax.yaxis.set_major_formatter(StrMethodFormatter('{x:,.2f}' if scale>1 else '{x:,.0f}'))
        save(fig,name,note)

    s=usd(data['channel_contribution']).set_index('sales_channel').loc[CHANNELS]
    fig,(ax,)=canvas('Which channel contributes more?',left=.16)
    labels=['Orders','Units','Net sales','Gross profit']
    left=np.zeros(4)
    for (ch,row),color in zip(s.iterrows(),COLORS):
        v=row[['order_count_share_pct','units_sold_share_pct','net_sales_share_pct','gross_profit_share_pct']].astype(float)
        bars=ax.barh(labels,v,left=left,color=color,height=.63)
        ax.bar_label(bars,labels=[f'{x:.1f}%' for x in v],label_type='center',color='white',weight='bold')
        left+=v.to_numpy()
    ax.set_xlim(0,100)
    ax.set_xticks([])
    ax.invert_yaxis()
    save(fig,'channel_contribution','Internet is shown in teal and Reseller in navy. Each row totals 100% within the USD group.')

    g=data['channel_profitability']
    fig,(ax,)=canvas('Product gross margin by recorded currency',
                   '29 Dec 2010 – 29 Nov 2013  /  A missing bar indicates no observed group')
    codes=sorted(g.currency_code.unique())
    for i,(ch,color) in enumerate(zip(CHANNELS,COLORS)):
        v=g[g.sales_channel==ch].set_index('currency_code').gross_margin_pct.reindex(codes)
        bars=ax.bar(np.arange(len(codes))+(i-.5)*.37,v,.36,color=color,label=ch)
        ax.bar_label(bars,labels=['' if pd.isna(x) else f'{x:.1f}%' for x in v],padding=4,fontsize=9)
    ax.axhline(0,color=GREY,lw=.8)
    ax.set_xticks(range(len(codes)),codes)
    ax.set_ylim(-13,56)
    ax.yaxis.set_major_formatter(PercentFormatter(100,0))
    legend(ax)
    save(fig,'gross_margin','Margins use total gross profit divided by total net sales within each channel and key.')

    g=data['channel_growth']
    fig,(ax,)=canvas('Monthly unit volume by channel',
                    'All currencies  /  Whole months inside the shared period  /  January 2011 – October 2013')
    for ch,color in zip(CHANNELS,COLORS):
        part=g[(g.grain=='channel_month') & (g.sales_channel==ch) & (g.shared_bounds_status=='WITHIN_BOUNDS')]
        ax.plot(pd.to_datetime(part.period_start),part.units_sold.where(part.eligible),color=color,
                marker='o',ms=4,lw=2,label=ch)
    ax.set_ylim(bottom=0)
    ax.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
    ax.set_ylabel('Units sold')
    ax.legend(loc='upper left',ncol=2,frameon=False)
    save(fig,'monthly_growth','Gaps show months without recorded sales. Matched-year comparisons use the Stage 06 month sets.')

    mix=usd(data['product_mix'])
    fig,axes=canvas('How does the product mix change by measure?',n=2,left=.07,bottom=.23)
    cats=['Bikes','Accessories','Clothing','Components']
    palette=[NAVY,TEAL,GOLD,'#9EBAC8']
    for ax,metric,title in zip(axes,['units_sold_share_pct','net_sales_share_pct'],['Share of units','Share of net sales']):
        left=np.zeros(2)
        for cat,color in zip(cats,palette):
            v=mix[mix.category==cat].set_index('sales_channel')[metric].reindex(CHANNELS,fill_value=0)
            bars=ax.bar(CHANNELS,v,bottom=left,color=color,width=.55)
            ax.bar_label(bars,labels=[f'{x:.1f}%' if x>7 else '' for x in v],label_type='center',
                         color='white' if color in COLORS else NAVY,weight='bold')
            left+=v.to_numpy()
        ax.set_title(title,pad=10)
        ax.yaxis.set_major_formatter(PercentFormatter(100,0))
    fig.legend(handles=[Patch(color=c,label=t) for c,t in zip(palette,cats)],loc='lower center',
               bbox_to_anchor=(.5,.085),ncol=4,frameon=False)
    save(fig,'product_mix','Small segments remain in the totals. Absent categories contribute no recorded units to this mix.')

    p=usd(data['shared_products']).query("coverage=='shared'")
    fig,(ax,)=canvas('Gross margins on shared products',height=6.4)
    for (cat,part),color in zip(p.groupby('category'),[TEAL,NAVY,GOLD,RED]):
        ax.scatter(part.gross_margin_pct_reseller,part.gross_margin_pct_internet,
                   color=color,s=28+170*part.equal_volume_units/p.equal_volume_units.max(),
                   alpha=.73,label=cat,edgecolors='white',linewidths=.6)
    ax.axvline(0,color=GREY,lw=1)
    ax.plot([-5,42],[-5,42],ls='--',color=GREY,lw=1)
    ax.set(xlabel='Reseller gross margin (%)',ylabel='Internet gross margin (%)',ylim=(15,73))
    ax.legend(frameon=False,ncol=3,loc='upper left')
    save(fig,'shared_products',f'{len(p)} shared SKUs. Marker area increases with matched volume. The dashed line marks equal margins.')

    b=usd(data['profit_decomposition']).iloc[0]
    cols=['reseller_only','volume','mix','price','discount','cost','internet_only']
    labels=['Reseller','Remove\nexclusive','Volume','Mix','Price','Discount','Cost','Add\nexclusive','Internet']
    values=[b.reseller_profit]+[b[c+'_effect'] for c in cols]+[b.internet_profit]
    fig,(ax,)=canvas('From reseller to internet gross profit',height=6.4,left=.085,bottom=.19)
    running=0
    for i,num in enumerate(np.array(values)/1e6):
        end=i in (0,len(values)-1)
        if end:
            running=0
        new=running+num
        color=(NAVY if i==0 else TEAL) if end else (TEAL if num>=0 else RED)
        ax.bar(i,num,bottom=running,color=color,width=.7)
        if i<len(values)-1:
            ax.plot([i+.35,i+.65],[new,new],color=GREY,lw=1,ls=':')
        ax.annotate(f'{num:.2f}' if end else f'{num:+.2f}',(i,max(new,running) if num>=0 else min(new,running)),
                    xytext=(0,6 if num>=0 else -6),textcoords='offset points',ha='center',
                    va='bottom' if num>=0 else 'top',fontsize=10,weight='bold')
        running=new
    ax.set_xticks(range(len(labels)),labels)
    ax.axhline(0,lw=.7,color=GREY)
    ax.set_ylabel('Recorded amount (millions)')
    ax.margins(y=.16)
    save(fig,'profit_bridge','Exclusive products enter separately. Common products use midpoint allocation. Rounding is below 0.01 million.')

    d=data['discount_impact'].query("sales_channel=='Reseller'").sort_values('gross_profit')
    fig,(ax,)=canvas('Would eliminating discounts remove reseller losses?',
                    'Recorded currency groups  /  29 Dec 2010 – 29 Nov 2013  /  Constant units and costs')
    for i,row in enumerate(d.itertuples()):
        ax.plot([row.gross_profit/1000,row.profit_without_discount/1000],[i,i],color='#BDD1D8',lw=5,zorder=1)
    for col,name,color in [('gross_profit','Recorded',NAVY),('profit_without_discount','No discount',TEAL)]:
        ax.scatter(d[col]/1000,range(len(d)),s=85,label=name,color=color,zorder=3)
    ax.axvline(0,lw=.8,color=RED)
    ax.set_yticks(range(len(d)),d.currency_code)
    ax.set_xlabel('Gross profit in thousands of recorded units per currency key')
    ax.set_ylim(-.6,len(d)+.35)
    ax.legend(frameon=False,loc='upper left')
    save(fig,'discount_impact','Read each row independently. The difference equals the recorded discount amount.')

    v=data['customer_behavior']
    fig,axes=canvas('Repeat purchasing and profit per buyer',
                    'Full observed histories  /  Purchase windows across keys  /  Profit for USD [100] only',n=2,left=.075)
    for i,(ch,color) in enumerate(zip(CHANNELS,COLORS)):
        part=v[(v.sales_channel==ch)&(v.grain=='channel_window')]
        bars=axes[0].bar(np.arange(len(part))+(i-.5)*.38,part.repeat_pct,.37,color=color,label=ch)
        axes[0].bar_label(bars,labels=[f'{v:.2f}' for v in part.repeat_pct],padding=3,fontsize=8)
        m=usd(v[v.sales_channel==ch]).set_index('buyer_type').profit_per_buyer.reindex(['one_order','repeat'])
        bars=axes[1].bar(np.arange(2)+(i-.5)*.38,m,.37,color=color)
        axes[1].bar_label(bars,labels=[f'{x:,.0f}' for x in m],padding=3)
    axes[0].set_xticks(range(5),['30d','60d','90d','180d','365d'])
    axes[0].set_ylim(0,120)
    axes[0].set_yticks(range(0,101,20))
    axes[0].legend(frameon=False,ncol=2,loc='upper left')
    axes[1].set_xticks(range(2),['One order','Repeat'])
    axes[1].margins(y=.22)
    axes[0].set_title('Second order among eligible buyers (%)')
    axes[1].set_title('Gross profit per USD buyer profile')
    save(fig,'customer_behavior','Eligibility changes by horizon. Buyer type uses the entire channel history across currencies.')

    v=usd(data['channel_concentration'])
    fig,axes=canvas('How concentrated are recorded sales?',
                    'USD [100]  /  Buyers over full history  /  Products in the shared period',n=2,left=.08)
    for ax,entity in zip(axes,['buyer','sku']):
        for i,(ch,color) in enumerate(zip(CHANNELS,COLORS)):
            row=v[(v.sales_channel==ch)&(v.entity==entity)].iloc[0]
            vals=[row.top1_pct,row.top5_pct,row.top20pct_pct]
            bars=ax.bar(np.arange(3)+(i-.5)*.37,vals,.36,color=color,label=ch)
            ax.bar_label(bars,fmt='%.1f',padding=3,fontsize=9)
        ax.set_xticks(range(3),['Top 1','Top 5','Top 20%'])
        ax.set_ylim(0,117)
        ax.yaxis.set_major_formatter(PercentFormatter(100,0))
        ax.set_title('Buyers' if entity=='buyer' else 'Business SKUs')
        ax.legend(loc='upper left',frameon=False,ncol=2)
    save(fig,'concentration','Ranked by net sales in each channel. Top 20% uses the ceiling of the member count times 0.20.')

    v=data['sensitivity_analysis'].query("sales_channel=='Reseller'")
    grid=v.pivot(index='scenario',columns='currency_code',values='scenario_margin_pct').reindex(v.scenario.unique())
    fig,(ax,)=canvas('Reseller gross margin under fixed-volume scenarios',
                    'Shared period  /  Each column retains its recorded currency key  /  Gross margin (%)',left=.235)
    ax.grid(False)
    ax.imshow(grid,cmap='RdBu',vmin=-13,vmax=13,aspect='auto')
    ax.set_xticks(range(len(grid.columns)),grid.columns)
    ax.set_yticks(range(len(grid)),grid.index)
    for (i,j),val in np.ndenumerate(grid.values):
        ax.text(j,i,f'{val:.2f}%',ha='center',va='center',color='white' if abs(val)>6.5 else NAVY,weight='bold')
    save(fig,'sensitivity','Illustrations only. The separate internet volume scenario is available in the CSV.')

    if 'geographic_comparison' in data:
        g=data['geographic_comparison'].query("grain=='territory_change'").copy()
        g['region']=g.sales_country+' / '+g.sales_region
        grid=g.pivot(index='region',columns='sales_channel',values='observed_change').reindex(columns=CHANNELS)
        flags=g.pivot(index='region',columns='sales_channel',values='both_ten_months').reindex(columns=CHANNELS)
        fig,(ax,)=canvas('Where did the two channels grow?',
                    'January–October 2013 less January–October 2012  /  All currencies  /  Units',height=7.6,left=.29,bottom=.12)
        ax.grid(False)
        limit=max(1,np.nanmax(np.abs(grid.values)))
        ax.imshow(grid,cmap='RdBu',vmin=-limit,vmax=limit,aspect='auto')
        ax.set_xticks([0,1],CHANNELS)
        ax.set_yticks(range(len(grid)),grid.index)
        for (i,j),val in np.ndenumerate(grid.values):
            label='—' if pd.isna(val) else f'{val:+,.0f}'+('' if str(flags.iloc[i,j])=='True' else ' *')
            ax.text(j,i,label,ha='center',va='center',color='white' if abs(val)>.55*limit else NAVY)
        save(fig,'geographic_comparison','* Fewer than ten observed months in at least one year. A dash means no observations on either side.')
    print('Saved',13 if 'geographic_comparison' in data else 12,'PNG charts to',FIGS)


if __name__=='__main__':
    main()
