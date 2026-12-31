"""Export nine management figures as PNGs."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'figures'
OUT.mkdir(exist_ok=True, parents=True)
ink,teal,red,gold,grey,line = '#16364A','#007F79','#B1434A','#A56413','#526F7B','#DCE7EA'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'text.color':ink,
    'axes.labelcolor':ink,'axes.edgecolor':line,'xtick.color':grey,'ytick.color':grey,
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
    'xtick.major.size':0,'ytick.major.size':0,'axes.axisbelow':True})


def read(name):
    return pd.read_csv(ROOT / 'reports' / 'tables' / ('20_'+name+'.csv'))


def page(n, title, sub, foot):
    fig = plt.figure(figsize=(14,8),facecolor='white')
    fig.text(.045,.94,'ENTERPRISE BI     /     STRATEGY REVIEW',color=teal,weight='bold',size=11)
    fig.text(.955,.94,f'20     /     {n:02d}',ha='right',color=grey,weight='bold',size=11)
    fig.text(.045,.855,title,size=24,weight='bold')
    fig.text(.045,.803,sub,color=grey,size=13)
    fig.add_artist(plt.Line2D([.045,.955],[.092,.092],transform=fig.transFigure,color=line))
    fig.text(.045,.042,foot,size=11.2,color=grey)
    return fig


def save(fig,name):
    fig.savefig(OUT / ('20_'+name+'.png'), dpi=150)
    plt.close(fig)


def score():
    s = read('scorecard')
    fig = page(1,'Online growth more than offset the reseller loss',
        'Recorded USD sales and product gross profit   /   January–October in both years',
        'Margins use total gross profit divided by total sales. Product costs exclude operating expenses. Figures use currency key 100.')
    for j in range(3):
        q = s.iloc[j]
        left = .045+j*.31
        fig.add_artist(Rectangle((left,.58),.29,.17,color='#EEF6F5',transform=fig.transFigure,zorder=-1))
        fig.text(left+.019,.697,q.Metric.upper(),size=11,weight='bold',color=grey)
        pct = j==2
        fig.text(left+.019,.615, f'{q.JanOct2013:.2f}%' if pct else f'${q.JanOct2013/1e6:.2f}M',size=25,weight='bold')
        fig.text(left+.274,.62, f'+{q.Difference:.2f} pp' if pct else f'{q.Difference/q.JanOct2012:+.2%}',size=14,ha='right',weight='bold',color=teal)
    labels = ['Product gross profit','2012','2013','Change']
    for i, t in enumerate(labels):
        fig.text([.055,.5,.715,.94][i],.48,t,ha='right' if i else 'left',size=12,color=grey,weight='bold')
    for j, k in enumerate([3,4,1]):
        q=s.iloc[k]
        y=.395-j*.105
        fig.add_artist(plt.Line2D([.045,.955],[y+.055]*2,color=line,transform=fig.transFigure))
        fig.text(.055,y,['Internet','Reseller','Combined'][j],weight='bold',size=16)
        for i,v in enumerate([q.JanOct2012,q.JanOct2013,q.Difference]):
            fig.text([.5,.715,.94][i],y,(f'{v:+,.0f}' if i==2 else f'{v:,.0f}'),ha='right',
                     color=red if v<0 else (teal if i==2 else ink),size=16,weight='bold' if j==2 else 'normal')
    save(fig,'scorecard')


def geography():
    g = read('opportunity').dropna(subset=['SalesChange'])
    fig=page(2,'Northwest sales grew in both channels, but profits diverged',
        'Change in recorded USD by territory and channel   /   January–October 2013 versus 2012',
        'Only territories with sales in all ten months of both windows appear. Points show historical changes, not estimates of market size.')
    ax=fig.add_axes([.12,.195,.825,.535])
    ax.axhline(0,color=grey,lw=1)
    ax.axvline(0,color=grey,lw=1)
    ax.grid(color=line,alpha=.55)
    ax.set(xlim=(-1.23,2.38),ylim=(-405,930),xlabel='Change in net sales (USD millions)',ylabel='Change in product gross profit (USD thousands)')
    for c, color,marker in [('Internet',teal,'o'),('Reseller',red,'D')]:
        d=g[g.Channel==c]
        ax.scatter(d.SalesChange/1e6,d.GPChange/1e3,s=100,color=color,label=c,zorder=3,marker=marker)
        for r in d.itertuples():
            dx,dy = (10,2)
            if c=='Internet' and r.Region in ['Germany','France']:dx,dy=(-10,2)
            if c=='Reseller' and r.Region=='Southeast':dx,dy=(-10,-16)
            if c=='Reseller' and r.Region=='Southwest':dx,dy=(10,-4)
            ax.annotate(r.Region,(r.SalesChange/1e6,r.GPChange/1e3),xytext=(dx,dy),
                        textcoords='offset points',ha='left' if dx>0 else 'right',color=color,size=10.5,weight='bold')
    ax.legend(loc='upper left',frameon=False)
    save(fig,'opportunity')


def bridge():
    g=read('growth').set_index('Channel').loc['Reseller']
    t=read('categories').query('Channel == "Reseller"').set_index('Category')
    cats=['Bikes','Components','Clothing','Accessories']
    fig=page(3,'Bikes explain 83% of the reseller profit decline',
        'Reseller product gross profit   /   January–October   /   Recorded USD thousands',
        'The four category changes reconcile the two endpoints. Accessories offset part of the losses in the other categories.')
    ax=fig.add_axes([.09,.205,.865,.53])
    vals=np.array([g.GP12]+list(t.loc[cats,'GPChange'])+[g.GP13])/1e3
    ax.axhline(0,color=grey)
    ax.grid(axis='y',color=line)
    cur=0
    for i,v in enumerate(vals):
        base=0 if i in (0,5) else cur
        cur=base+v
        color=ink if i in (0,5) else teal if v>0 else red
        ax.bar(i,v,bottom=base,width=.65,color=color)
        if i<5:ax.plot([i+.325,i+.675],[cur,cur],ls=':',color=grey)
        ax.text(i,cur+(24 if v>0 else -24), f'{v:,.1f}' if i in (0,5) else f'{v:+,.1f}',
                ha='center',weight='bold',va='bottom' if v>0 else 'top',color=color)
    ax.set_xticks(range(6),['2012']+cats+['2013'])
    ax.set_ylim(-390,870)
    save(fig,'profit_bridge')


def retention():
    d=read('retention')
    fig=page(4,'Reseller reorders rise sharply between 90 and 180 days',
        'Second order within each follow-up window   /   All currencies   /   Full observed customer histories',
        'Each horizon has its own eligible population. The bars cannot be subtracted to estimate a transition rate for one fixed cohort.')
    ax=fig.add_axes([.095,.24,.84,.475])
    for j,(channel,col) in enumerate([('Internet',teal),('Reseller',ink)]):
        a=d[d.Channel==channel].sort_values('HorizonDays')
        rects=ax.bar(np.arange(5)+(j-.5)*.37,a.RepeatPct,width=.34,color=col,label=channel)
        ax.bar_label(rects,labels=[f'{v:.2f}%' for v in a.RepeatPct],padding=4,size=10.5,color=col)
    ax.set_xticks(range(5),[f'{x} days' for x in a.HorizonDays])
    ax.set_ylim(0,108)
    ax.grid(axis='y',color=line)
    ax.set_ylabel('Eligible buyers with a second order (%)')
    ax.legend(loc='upper left',frameon=False,ncol=2)
    fig.text(.095,.145,'Eligible at 180 days     /     12,489 internet customers     •     427 reseller accounts',weight='bold',size=12)
    save(fig,'retention')


def costs():
    c=read('costs')
    fig=page(5,'Two departments account for 97% of expense growth',
        'Change in operating expense   /   USD organizations   /   Posting Block 3 less Block 2   /   USD thousands',
        'Block 3 includes closing adjustments and intercompany activity. Check allocations before treating these increases as controllable costs.')
    ax=fig.add_axes([.30,.19,.655,.53])
    vals=c.Change/1000
    bars=ax.barh(range(len(c)),vals,color=[gold,gold,ink,ink,ink,ink,teal],height=.57)
    for i,v in enumerate(vals):ax.text(max(v,0)+12,i,f'{v:+,.1f}',va='center',weight='bold')
    ax.set_yticks(range(7),[x.replace('Executive General and Administration','Executive and administration') for x in c.DepartmentGroupName])
    ax.invert_yaxis()
    ax.set_xlim(-20,875)
    ax.axvline(0,color=grey,lw=.8)
    ax.grid(axis='x',color=line)
    save(fig,'costs')


def matrix(risk):
    x=read('risks' if risk else 'actions')
    fig=page(6 if risk else 8,'Bike losses and unprofitable growth lead the risk review' if risk else 'Which actions justify the effort?',
        'Proposed risk assessment   /   Cell value = severity × exposure' if risk else 'Proposed priorities   /   Score = twice the impact rating minus effort',
        'Ratings reflect management judgment on a 1–5 scale. Exposure describes the breadth of the issue, not the probability of a loss.' if risk else
        'Higher scores favor broad impact and lower effort. Revisit the ratings with owners before allocating staff or approving spend.')
    ax=fig.add_axes([.10,.205,.41,.53])
    for i in range(1,6):
        for j in range(1,6):
            score=i*j if risk else 2*j-i
            palette=['#F1F4F6','#F9E4BC','#F8C5B9','#EA9D9F'] if risk else ['#F3F5F7','#DEEBEF','#A9DED6','#6DC7B7']
            col=palette[sum(score>=k for k in ([6,12,16] if risk else [1,4,7]))]
            ax.add_patch(Rectangle((i-.5,j-.5),1,1,facecolor=col,edgecolor='white',lw=2))
            ax.text(i+.35,j+.30,str(score),ha='right',color=grey,size=9)
    ax.set(xticks=range(1,6),yticks=range(1,6),xlim=(.5,5.5),ylim=(.5,5.5),
           xlabel='Exposure' if risk else 'Effort',ylabel='Severity' if risk else 'Impact')
    for (i,j),g in x.groupby(['Exposure','Severity'] if risk else ['Effort','Impact']):
        ax.text(i,j-.04,' · '.join(g.ID),size=14,weight='bold',ha='center',va='center')
    fig.text(.56,.71,'RISK' if risk else 'ACTION',weight='bold',color=grey)
    fig.text(.94,.71,'SCORE',ha='right',weight='bold',color=grey)
    for i,r in enumerate(x.itertuples()):
        y=.648-i*.062
        fig.text(.56,y,r.ID,color=teal,weight='bold')
        fig.text(.60,y,r.Risk if risk else r.Action,size=12)
        fig.text(.94,y,str(r.RiskScore if risk else r.PriorityScore),ha='right',weight='bold')
    save(fig,'risk_heatmap' if risk else 'impact_effort')


def pricing():
    t=read('pricing_cases').query('Scope == "All ten"')
    fig=page(7,'Eight of ten bikes cover cost under the modeled prices',
        'USD reseller pilot   /   Resulting product gross profit on the ten selected SKUs   /   USD thousands',
        'SKU minima assign each bike its least favorable tested volume case. Unit costs stay fixed. Gains exclude substitution and pilot expenses.')
    ax=fig.add_axes([.085,.225,.408,.44])
    ax.axhline(0,color=grey)
    ax.grid(axis='y',color=line)
    ax.set_title('Profit improvement at SKU minima',loc='left',pad=19,weight='bold',size=13)
    p=read('pilot')
    vals=[t.iloc[0].GP/1000,p.head(2).WorstGain.sum()/1000,p.iloc[2:].WorstGain.sum()/1000,t.iloc[-1].GP/1000]
    ax.set_ylim(-475,185)
    cur=0
    for i,v in enumerate(vals):
        base=cur if i in (1,2) else 0
        cur=base+v
        col=[red,teal,teal,ink][i]
        ax.bar(i,v,bottom=base,color=col,width=.65)
        if i<3:ax.plot([i+.325,i+.675],[cur,cur],ls=':',color=grey)
        ax.text(i,cur+(11 if v>0 else -12),f'{v:+,.1f}',va='bottom' if v>0 else 'top',ha='center',color=col,weight='bold')
    ax.set_xticks(range(4),['Recorded','First two','Other eight','Result'],fontsize=10.7)
    ax=fig.add_axes([.57,.225,.385,.44])
    ax.set_title('Profit at a common volume drop',loc='left',pad=19,weight='bold',size=13)
    ax.grid(axis='y',color=line)
    v=t.GP.iloc[1:5]/1000
    bars=ax.bar(range(4),v,color=teal,width=.63)
    ax.bar_label(bars,labels=[f'{x:,.1f}' for x in v],padding=6,weight='bold')
    ax.set_xticks(range(4),t.Case.iloc[1:5],fontsize=10.7)
    ax.set_ylim(0,150)
    save(fig,'pricing_scenarios')


def plan():
    fig=page(9,'A 90-day plan for testing growth and protecting margin',
        'Proposed milestones from approval   /   Each team has a decision to make at the end of the pilot',
        'The 90-day review is interim for retention. Preserve the control group until the full 180-day follow-up window has elapsed.')
    rows=[
      ('Pricing','Verify SKU costs','Test two prices','Check account profit'),
      ('Inventory','Check issue feed','Audit 23 keys','Verify usable history'),
      ('Sales operations','Confirm quota units','Reconcile targets','Approve or hold rankings'),
      ('Finance','Map allocations','Review cost drivers','Verify service impact'),
      ('Regional sales','Check territory mix','Test local offers','Measure contribution'),
      ('E-commerce','Confirm offer cost','Test cross-sell','Check basket profit'),
      ('CRM','Set eligibility','Track exposure','Keep 180-day holdout'),
      ('Planning','Repeat backtests','Compare baselines','Review bias and error')]
    xs=[.055,.266,.494,.723]
    for j,h in enumerate(['OWNER','BY DAY 30','BY DAY 60','BY DAY 90']):
        fig.text(xs[j],.703,h,weight='bold',color=teal,size=12)
    for i,row in enumerate(rows):
        y=.64-i*.067
        fig.add_artist(plt.Line2D([.045,.955],[y+.041]*2,color=line,transform=fig.transFigure))
        for j,s in enumerate(row):fig.text(xs[j],y,s,weight='normal' if j else 'bold',size=11.4)
    save(fig,'roadmap')


if __name__ == '__main__':
    score()
    geography()
    bridge()
    retention()
    costs()
    matrix(True)
    pricing()
    matrix(False)
    plan()
    print('Nine PNG figures written to', OUT)
