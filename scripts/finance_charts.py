"""Generate the Stage 18 PNG figures using only the exported tables."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

N,T,R,G,M = '#18354b','#087e79','#b54b52','#ce9137','#576f7b'
plt.rcParams.update({'text.color':N,'axes.titlecolor':N,'axes.titleweight':'bold',
                     'axes.labelcolor':M,'xtick.color':M,'ytick.color':M})


def page(title, note, rows=1):
    f,axs=plt.subplots(rows,2,figsize=(14,4.7 if rows==1 else 8.6),squeeze=False)
    f.subplots_adjust(left=.085,right=.96,top=.72 if rows==1 else .82,bottom=.18 if rows==1 else .11,hspace=.6,wspace=.31)
    f.text(.045,.94,title,size=20,weight='bold',va='top')
    f.text(.045,.83 if rows==1 else .875,note,size=11,va='top',color=M)
    for a in axs.flat:
        a.spines[:].set_visible(False)
        a.tick_params(length=0)
        a.set_axisbelow(True)
        a.grid(axis='y',alpha=.15)
    return f,axs.flat


def pair(a, labels, old, new, title, legend=('Block 2','Block 3'),pct=False):
    pos=np.arange(len(labels))
    for j,(v,color) in enumerate([(old,N),(new,T)]):
        bars=a.bar(pos+(j-.5)*.37,v,.35,color=color,label=legend[j])
        a.bar_label(bars,labels=[f'{i:.1f}%' if pct else f'{i:.2f}' for i in v],padding=3,size=9)
    a.set_xticks(pos,labels)
    a.set_title(title,loc='left',pad=10)
    a.set_ylim(min(0,min(old),min(new))*1.6,max(max(old),max(new))*1.35)
    a.legend(ncol=2,frameon=False,fontsize=9,loc='upper right')


def draw(root):
    folder=root/'assets/figures'
    folder.mkdir(parents=True,exist_ok=True)
    def read(name):
        return pd.read_csv(root/'reports/tables'/('18_'+name+'.csv'))
    def finish(f,name,note):
        f.text(.045,.04,note,size=10,color=M)
        f.savefig(folder/('18_'+name+'.png'),dpi=160)
        plt.close(f)
    s=read('statements')
    usd=s[s.currency=='USD'].set_index('block')
    org=read('organizations')
    dept=read('departments')
    trend=read('trend')
    f,ax=page('USD sales rose while operating profit fell','Five organizations   /   Recorded USD millions except margins   /   Each block includes 12 regular postings and closing adjustments',2)
    cols=['net_sales','gross_profit','opex','operating_profit','net_income']
    pair(ax[0],['Sales','Gross profit','Op. costs','Op. profit','Net income'],*[usd.loc[i,cols].astype(float)/1e6 for i in [2,3]],'Income statement')
    for col,name,color in [('operating_profit_pct','Operating',T),('net_income_pct','Net',N)]:
        ax[1].plot([1,2,3],usd[col],color=color,lw=2.6,marker='o',label=name)
        for i,v in usd[col].items():
            ax[1].text(i,v+.75,f'{v:.2f}%',ha='center',color=color)
    ax[1].set(xticks=[1,2,3],xticklabels=['Block 1','Block 2','Block 3'],ylim=(15,33),xlim=(.8,3.2))
    ax[1].set_title('Margins (%)',loc='left',pad=10)
    ax[1].legend(frameon=False,ncol=2,loc='upper right')
    o=org[org.currency=='USD'].pivot(index='org',columns='block',values='operating_profit')/1e6
    v=(o[3]-o[2]).sort_values()
    a=ax[2]
    a.barh(v.index.astype(str),v,color=np.where(v<0,R,T),height=.56)
    a.axvline(0,color=M,lw=.8)
    a.bar_label(a.containers[0],fmt='%+.3f',padding=4,size=9)
    a.set_xlim(-.9,1.15)
    a.set_title('Operating profit change by organization key',loc='left')
    d=dept[dept.currency=='USD'].pivot(index='department',columns='block',values='expense')/1e6
    v=(d[3]-d[2]).sort_values()
    a=ax[3]
    a.barh(v.index.astype(str),v,color=np.where(v>0,G,T),height=.58)
    a.bar_label(a.containers[0],fmt='%+.3f',padding=4,size=9)
    a.set_xlim(-.17,.95)
    a.set_title('Operating cost change by department key',loc='left')
    finish(f,'dashboard','Block 2 covers 29 Dec 2011 to 27 Dec 2012. Block 3 covers 28 Dec 2012 to 28 Dec 2013. Intercompany sales are included.')
    f,ax=page('How did margins change across reporting periods?','Regular posting sequence   /   Amounts stay in each organization’s currency   /   Missing series indicate no reporting coverage',2)
    for a,code in zip(ax,['USD','CAD','EUR','AUD']):
        t=trend[trend.currency==code]
        for col,label,c in [('gross_profit_pct','Gross',N),('operating_profit_pct','Operating',T),('net_income_pct','Net',G)]:
            a.plot(t.posting,t[col],label=label,color=c,marker='.',lw=1.8)
        a.axhline(0,color=M,lw=.7)
        a.set_title(code+'   /   Margin (%)',loc='left')
        a.legend(frameon=False,ncol=3,fontsize=9,loc='lower right' if code=='AUD' else 'upper right')
        a.set_ylim(min(-5,t.operating_profit_pct.min()-6,t.net_income_pct.min()-6),110)
        a.set_xticks(np.arange(t.posting.min(),37,3).tolist()+[36])
    finish(f,'trend','Each point represents one posting date with trade sales. Separate closing entries appear in block totals. The calendar table maps the sequence to dates.')
    f,ax=page('What drove the budget shortfall?','Operating profit effects in thousands of the currency shown   /   Matched lines only   /   29 Dec 2010 to 29 Nov 2011')
    budget=read('budget')
    for a,code in zip(ax,['USD','CAD']):
        b=budget[budget.currency==code].iloc[0]
        v=np.array([b.net_sales_gap,-b.cogs_gap,-b.opex_gap,b.operating_profit_gap])/1000
        a.bar(np.arange(4),v,color=[T if i>=0 else R for i in v[:3]]+[N],width=.6)
        a.bar_label(a.containers[0],fmt='%+.1f',padding=4)
        a.set_xticks(np.arange(4),['Net sales','Cost of sales','Op. expenses','Total gap'])
        a.axhline(0,color=M,lw=.8)
        a.set_ylim(v.min()*1.28,max(v.max(),abs(v.min())*.2)*1.45)
        a.set_title(code+'   /   Actual less budget',loc='left')
    finish(f,'budget','Cost reductions add to profit. The first three bars sum to the total gap. No budget comparison is available for EUR or AUD.')
    f,ax=page('Which organizations generated operating profit?','Block 3   /   Operating margin by organization key and currency   /   USD costs shown separately')
    z=org[org.block==3].sort_values('operating_profit_pct')
    a=ax[0]
    a.barh(z.currency+' '+z.org.astype(str),z.operating_profit_pct,color=np.where(z.operating_profit_pct.lt(0),R,T))
    a.bar_label(a.containers[0],fmt='%.1f%%',padding=4,fontsize=9)
    a.set_xlim(min(-11,z.operating_profit_pct.min()-9),z.operating_profit_pct.max()+11)
    a.axvline(0,color=M,lw=.8)
    a.set_title('Operating margin (%)',loc='left')
    costs=read('cost_drivers').query("currency=='USD' and block==3").nlargest(5,'expense')
    a=ax[1]
    a.barh(costs.description.iloc[::-1],costs.share_pct.iloc[::-1],color=N)
    a.bar_label(a.containers[0],fmt='%.1f%%',padding=4)
    a.set_xlim(0,82)
    a.set_title('Five largest USD costs as a share of operating expenses',loc='left',fontsize=11)
    finish(f,'organizations','Organizations may carry different overhead responsibilities. Compare cost allocations before drawing conclusions about local performance.')
