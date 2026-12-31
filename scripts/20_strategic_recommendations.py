"""Model separate decision cases and record proposed owners and review dates."""
from pathlib import Path
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / 'reports' / 'tables'
# Illustrations only. Each order incurs this cost, including unchanged baskets.
COST_PER_BIKE_ORDER = 0.50
LIFTS_PP = [0, 1, 3, 5]
SAVING_PCT = [0, 1, 2, 5]


def read(name):
    return pd.read_csv(OUT / ('20_' + name + '.csv'))


def write(name, df):
    df.to_csv(OUT / ('20_' + name + '.csv'), index=False, float_format='%.8f')


def what_if():
    p = read('pilot')
    rows = []
    for label, x in [('Top two', p.head(2)), ('All ten', p)]:
        for case in ['Recorded','0% drop','5% drop','10% drop','20% drop','SKU minima']:
            if case == 'Recorded':
                sales, cost = x.Sales, x.Cost
            else:
                if case == 'SKU minima':
                    drop = (x.TrialGP >= 0).astype(float) * .20
                else:
                    drop = int(case.split('%')[0]) / 100
                sales, cost = x.TrialSales * (1-drop), x.Cost * (1-drop)
            gp = sales-cost
            rows.append([label,case,sales.sum(),gp.sum(),gp.sum()-x.GP.sum(),
                         (gp>=0).sum(), x.GP.sum()])
    write('pricing_cases',pd.DataFrame(rows,columns=['Scope','Case','Sales','GP','Gain','NonNegative','RecordedGP']))

    a = read('attachment').iloc[0]
    rows = []
    for lift in LIFTS_PP:
        if not 0 <= lift <= 100-a.AttachPct:
            raise ValueError('Attachment uplift exceeds available orders')
        extra = a.BikeOrders * lift / 100
        cost = a.BikeOrders * COST_PER_BIKE_ORDER
        rows.append([lift,extra,extra*a.GPperAttachedOrder,cost,extra*a.GPperAttachedOrder-cost,
                     100*COST_PER_BIKE_ORDER/a.GPperAttachedOrder])
    write('attachment_cases',pd.DataFrame(rows,columns=['LiftPP','ExpectedNewBaskets','IncrementalGP',
          'OfferCost','AfterOfferCost','BreakEvenPP']))

    f = read('finance').set_index('Block')
    a, b = f.loc[2], f.loc[3]
    base = read('costs').head(2).Block3.sum()
    gap = a.OperatingProfit / a.NetSales * b.NetSales - b.OperatingProfit
    rows = []
    for pct in SAVING_PCT:
        benefit = base*pct/100
        rows.append([pct,base,benefit,b.OperatingProfit+benefit,
                     (b.OperatingProfit+benefit)/b.NetSales*100,gap-benefit])
    write('cost_cases',pd.DataFrame(rows,columns=['ReductionPct','ExpenseBase','Savings',
          'OperatingProfit','OperatingMarginPct','GapToBlock2Margin']))

    g = read('growth')
    x = g[['Sales12','Sales13','GP12','GP13']].sum()
    points = [
        ('Net sales',x.Sales12,x.Sales13,'USD'),
        ('Product gross profit',x.GP12,x.GP13,'USD'),
        ('Gross margin',100*x.GP12/x.Sales12,100*x.GP13/x.Sales13,'percent'),
        ('Internet profit',g.iloc[0].GP12,g.iloc[0].GP13,'USD'),
        ('Reseller profit',g.iloc[1].GP12,g.iloc[1].GP13,'USD')]
    t = pd.DataFrame(points, columns=['Metric','JanOct2012','JanOct2013','Unit'])
    t['Difference'] = t.JanOct2013 - t.JanOct2012
    write('scorecard', t)
    geo = read('territory')
    geo['Action'] = 'Check coverage'
    for pos,neg,action in [(True,True,'Review margin'),(True,False,'Test growth'),
                           (False,True,'Diagnose decline'),(False,False,'Protect profit')]:
        geo.loc[geo.Complete & (geo.SalesChange>0).eq(pos) & (geo.GPChange<0).eq(neg),'Action'] = action
    write('opportunity',geo[['Channel','Region','Months12','Months13','SalesChange',
          'GPChange','MarginPct13','Action']])


def decisions():
    # Scores express proposed review priorities, not measured probabilities.
    rows = [
    ('A','Bike pricing','Pricing lead',5,3,'Losses on bikes',5,4,'losses',
     'Check prices and product versions for the top two bikes','Pilot against comparable reseller accounts','Expand only with positive incremental total account GP and no material substitution'),
    ('B','Inventory audit','Inventory control',4,1,'Incomplete movements',4,4,'inventory_review',
     'Reconcile the movement feed and keys 477 and 480','Review all 23 priority keys and posting dates','Keep cover blank until the feed is complete and outbound units are positive'),
    ('C','Cost review','Finance controller',5,4,'Operating margin decline',5,3,'costs',
     'Separate allocations from headcount changes','Verify controllable costs with Corporate and R&D','Approve savings only after service and delivery checks'),
    ('D','Repeat purchase','CRM lead',4,4,'Weak online repeat',3,4,'retention',
     'Set buyer eligibility and randomize outreach','Check exposure and early order counts','Keep holdout intact until 180 days and require positive incremental profit per buyer'),
    ('E','Basket trial','E-commerce lead',3,2,'Offer cost overrun',2,3,'attachment_cases',
     'Confirm offer cost and accessory availability','Randomize checkout suggestions by buyer','Require positive incremental basket GP after cost with stable checkout completion'),
    ('F','Quota controls','Sales operations',4,2,'Unverified quota units',4,3,'quota',
     'Verify quota currency and duplicates','Recompute eligible employee quarters','Release rankings only after finance approval'),
    ('G','Territory tests','Regional lead',4,3,'Unprofitable growth',4,5,'territory',
     'Check Southwest online capacity and Northwest reseller prices','Compare incremental spend with matched areas','Scale only with positive incremental contribution after acquisition costs'),
    ('H','Forecast review','Demand planning',3,3,'Forecast error',3,3,'forecast',
     'Reproduce channel backtests','Compare with previous-month forecasts','Review error and bias monthly before expanding commitments')]
    t = pd.DataFrame(rows,columns=['ID','Action','Owner','Impact','Effort','Risk','Severity','Exposure',
                                   'Evidence','Day30','Day60','Day90'])
    t['RiskScore'] = t.Severity * t.Exposure
    t['PriorityScore'] = 2*t.Impact - t.Effort
    t['Evidence'] = '20_' + t.Evidence + '.csv'
    write('actions',t.sort_values(['PriorityScore','ID'],ascending=[False,True]))
    write('risks',t[['ID','Risk','Severity','Exposure','RiskScore','Owner','Evidence','Day90']].sort_values(
        ['RiskScore','ID'], ascending=[False,True]))


if __name__ == '__main__':
    what_if()
    decisions()
    print('Pricing, basket and cost scenarios and eight review plans written.')
