"""Build Stage 19 model tables from the official warehouse and prior validated reports."""
from pathlib import Path
from zipfile import ZipFile
import pandas as pd
import numpy as np
import hashlib

ROOT = Path(__file__).resolve().parents[1]
SOURCE_ZIP = ROOT / 'dataset/AdventureWorksDW-data-warehouse-install-script.zip'
PROCESSED = ROOT / 'data/processed'
REPORTS = ROOT / 'reports/tables'
OUT = ROOT / 'powerbi/data'
START, END = '2010-12-29', '2013-11-29'
checks = []


def check(name, condition):
    checks.append((name, 'PASS' if bool(condition) else 'FAIL'))
    if not condition:
        raise ValueError(name)


def read_report(name):
    path = REPORTS / (name + '.csv')
    return pd.read_csv(path if path.is_file() else ROOT / 'data/stage19_inputs' / path.name)


def read_table(name, columns):
    # positions are zero-based positions in the original pipe-delimited files.
    prepared = PROCESSED / (name + '.csv.gz')
    if prepared.is_file():
        return pd.read_csv(prepared, usecols=list(columns.values()), dtype=str)
    if SOURCE_ZIP.is_file():
        with ZipFile(SOURCE_ZIP) as archive, archive.open(name + '.csv') as stream:
            frame = pd.read_csv(stream, sep='|', header=None, usecols=list(columns),
                                dtype=str, encoding='utf-8-sig', quoting=3)
        return frame.rename(columns=columns)
    raise FileNotFoundError(f'Place {prepared.name} in data/processed or the official warehouse ZIP in dataset/.')


def write(name, frame):
    OUT.mkdir(parents=True, exist_ok=True)
    frame.to_csv(OUT / (name + '.csv'), index=False, float_format='%.6f')


def rename(frame, pairs):
    return frame[list(pairs)].rename(columns=pairs)


def num(frame, fields):
    for field in fields:
        frame[field] = pd.to_numeric(frame[field], errors='raise')
    return frame


def run():
    currency = read_table('DimCurrency', {0:'CurrencyKey',1:'CurrencyAlternateKey'})
    currency = num(currency,['CurrencyKey']).rename(columns={'CurrencyAlternateKey':'Currency'})
    territory = read_table('DimSalesTerritory',{0:'SalesTerritoryKey',2:'SalesTerritoryRegion',3:'SalesTerritoryCountry',4:'SalesTerritoryGroup'})
    territory = num(territory,['SalesTerritoryKey']).rename(columns={'SalesTerritoryKey':'TerritoryKey','SalesTerritoryRegion':'Region','SalesTerritoryCountry':'Country','SalesTerritoryGroup':'Group'})
    territory['Territory'] = territory.Country + ' | ' + territory.Region
    product = read_table('DimProduct',{0:'ProductKey',1:'ProductAlternateKey',2:'ProductSubcategoryKey',5:'EnglishProductName'})
    product['ProductKey'] = pd.to_numeric(product.ProductKey)
    product['ProductSubcategoryKey'] = pd.to_numeric(product.ProductSubcategoryKey, errors='coerce')
    sub = num(read_table('DimProductSubcategory',{0:'ProductSubcategoryKey',2:'EnglishProductSubcategoryName',5:'ProductCategoryKey'}),['ProductSubcategoryKey','ProductCategoryKey'])
    cat = num(read_table('DimProductCategory',{0:'ProductCategoryKey',2:'EnglishProductCategoryName'}),['ProductCategoryKey'])
    product = product.merge(sub,on='ProductSubcategoryKey',how='left',validate='m:1').merge(cat,on='ProductCategoryKey',how='left',validate='m:1')
    product = rename(product,{'ProductKey':'ProductKey','ProductAlternateKey':'SKU','EnglishProductName':'Product','EnglishProductSubcategoryName':'Subcategory','EnglishProductCategoryName':'Category'}).fillna({'Category':'Unclassified','Subcategory':'Unclassified'})
    sales = []
    for channel,shift,buyer in [('Internet',0,'CustomerKey'),('Reseller',1,'ResellerKey')]:
        fields={0:'ProductKey',1:'OrderDateKey',4:buyer,6+shift:'CurrencyKey',7+shift:'SalesTerritoryKey',8+shift:'SalesOrderNumber',9+shift:'SalesOrderLineNumber',11+shift:'OrderQuantity',13+shift:'ExtendedAmount',15+shift:'DiscountAmount',17+shift:'TotalProductCost',18+shift:'SalesAmount'}
        d=read_table('Fact'+channel+'Sales',fields)
        num(d,['ProductKey','OrderDateKey',buyer,'CurrencyKey','SalesTerritoryKey','SalesOrderLineNumber','OrderQuantity','ExtendedAmount','DiscountAmount','TotalProductCost','SalesAmount'])
        check(channel+' source row count',len(d)==(60398 if channel=='Internet' else 60855))
        check(channel+' order line key unique',not d.duplicated(['SalesOrderNumber','SalesOrderLineNumber']).any())
        d['Date']=pd.to_datetime(d.OrderDateKey.astype(str),format='%Y%m%d').dt.strftime('%Y-%m-%d')
        d=d[d.Date.between(START,END)].copy()
        d['Channel']=channel
        d['OrderKey']=channel[0]+'-'+d.SalesOrderNumber
        d['BuyerKey']=channel[0]+'-'+d[buyer].astype(str)
        d['GrossProfit']=d.SalesAmount-d.TotalProductCost
        sales.append(rename(d,{'Channel':'Channel','Date':'Date','CurrencyKey':'CurrencyKey','SalesTerritoryKey':'TerritoryKey','ProductKey':'ProductKey','OrderKey':'OrderKey','BuyerKey':'BuyerKey','SalesOrderLineNumber':'Line','OrderQuantity':'Units','ExtendedAmount':'Extended','DiscountAmount':'Discount','SalesAmount':'NetSales','TotalProductCost':'ProductCost','GrossProfit':'GrossProfit'}))
    s=pd.concat(sales,ignore_index=True)
    check('common period count',len(s)==113623 and s.Units.sum()==267146 and s.OrderKey.nunique()==28332)
    check('all sales product keys match',s.ProductKey.isin(product.ProductKey).all())
    check('all sales territory keys match',s.TerritoryKey.isin(territory.TerritoryKey).all())
    reference=read_report('05_sales_kpis_common_period').set_index(['sales_channel','currency_key']).sort_index()
    observed=s.groupby(['Channel','CurrencyKey']).agg(sales_lines=('Line','size'),order_count=('OrderKey','nunique'),units_sold=('Units','sum'),net_sales=('NetSales','sum'),product_cost=('ProductCost','sum'),gross_profit=('GrossProfit','sum'),discount_amount=('Discount','sum')).sort_index()
    check('currency/channel population identical to Stage 05',list(observed.index)==list(reference.index))
    for metric in observed.columns:
        check('Stage 05 '+metric,np.allclose(observed[metric],reference[metric],rtol=0,atol=.00011))
    # Independently reconcile category totals, not order counts across categories.
    category=s.merge(product[['ProductKey','Category']],on='ProductKey',validate='m:1').groupby(['Channel','CurrencyKey','Category']).agg(net_sales=('NetSales','sum'),gross_profit=('GrossProfit','sum')).sort_index()
    prev=read_report('08_category_performance').query("scope=='common_period' and classification_level=='category'").set_index(['sales_channel','currency_key','category']).sort_index()
    check('Stage 08 category keys',list(category.index)==list(prev.index))
    check('Stage 08 category revenue/profit',np.allclose(category,prev[list(category.columns)],rtol=0,atol=.00011))
    ckeys=sorted(s.CurrencyKey.unique())
    c=currency[currency.CurrencyKey.isin(ckeys)].copy()
    check('all currency keys match',len(c)==len(ckeys))
    write('Currency',c); write('Channel',pd.DataFrame({'Channel':['Internet','Reseller']}))
    dates=pd.DataFrame({'Date':pd.date_range(START,END).strftime('%Y-%m-%d')})
    dates['Month']=dates.Date.str[:7];dates['Year']=dates.Date.str[:4].astype(int)
    dates['FullMonth']=dates.Month.between('2011-01','2013-10').astype(int)
    dates['SalesWindow']=np.select(
        [dates.Month.between('2012-01','2012-10'),dates.Month.between('2013-01','2013-10')],
        ['Jan-Oct 2012','Jan-Oct 2013'],default='Other shared dates')
    write('Date',dates);write('Territory',territory);write('Product',product);write('Sales',s)
    # Compact independent tables for all-history customer analysis.
    code=dict(zip(c.Currency,c.CurrencyKey))
    buyer=rename(read_report('10_buyer_coverage'),{'sales_channel':'Channel','master_buyers':'MasterBuyers','observed_buyers':'ObservedBuyers','repeat_buyers':'RepeatBuyers','one_order_buyers':'OneOrderBuyers'})
    check('Stage 10 buyer coverage',buyer.ObservedBuyers.sum()==19119 and (buyer.RepeatBuyers+buyer.OneOrderBuyers).equals(buyer.ObservedBuyers))
    write('Buyers',buyer)
    repeat=rename(read_report('11_repeat_windows').query("cohort_month=='ALL'"),{'sales_channel':'Channel','horizon_days':'HorizonDays','eligible_buyers':'Eligible','repeat_buyers':'Repeat'})
    check('Stage 11 horizons',len(repeat)==10 and repeat.Eligible.ge(repeat.Repeat).all());write('Repeat',repeat)
    seg=rename(read_report('10_segment_summary'),{'sales_channel':'Channel','currency_key':'CurrencyKey','segment':'Segment','buyer_count':'Profiles','net_sales':'NetSales','gross_profit':'GrossProfit'})
    write('Segment',seg)
    # Financial groups retain their own posting blocks and organization currency.
    org=num(read_table('DimOrganization',{0:'OrganizationKey',3:'OrganizationName',4:'CurrencyKey'}),['OrganizationKey','CurrencyKey'])
    dept=num(read_table('DimDepartmentGroup',{0:'DepartmentGroupKey',2:'DepartmentGroupName'}),['DepartmentGroupKey'])
    fin=rename(read_report('18_organizations'),{'currency':'Currency','block':'Block','org':'OrganizationKey','net_sales':'NetSales','cogs':'CostOfSales','gross_profit':'GrossProfit','opex':'OperatingExpenses','operating_profit':'OperatingProfit','net_income':'NetIncome'})
    fin['CurrencyKey']=fin.Currency.map(code)
    fin=fin.merge(org[['OrganizationKey','OrganizationName','CurrencyKey']],on=['OrganizationKey','CurrencyKey'],validate='m:1')
    check('Stage 18 organization rows',len(fin)==23)
    base=read_report('18_statements').set_index(['currency','block']).sort_index()
    check('Stage 18 organization profit',np.allclose(fin.groupby(['Currency','Block']).OperatingProfit.sum().sort_index(),base.operating_profit,atol=.00011,rtol=0))
    check('Stage 18 earnings reconciliation',len(read_report('18_earnings_check'))==276 and read_report('18_earnings_check').difference.eq(0).all())
    write('Finance',fin.drop(columns='Currency'))
    dep=rename(read_report('18_departments'),{'currency':'Currency','block':'Block','department':'DepartmentGroupKey','expense':'Expense'})
    dep['CurrencyKey']=dep.Currency.map(code)
    dep=dep.merge(dept,on='DepartmentGroupKey',validate='m:1');write('Department',dep.drop(columns='Currency'))
    budget=rename(read_report('18_budget'),{'currency':'Currency','net_sales_actual':'ActualSales','net_sales_budget':'BudgetSales','cogs_actual':'ActualCost','cogs_budget':'BudgetCost','opex_actual':'ActualExpense','opex_budget':'BudgetExpense','operating_profit_actual':'ActualProfit','operating_profit_budget':'BudgetProfit','operating_profit_gap':'ProfitGap'})
    budget['CurrencyKey']=budget.Currency.map(code)
    check('budget variance reconciles',np.allclose(budget.ActualProfit-budget.BudgetProfit,budget.ProfitGap,atol=.00011,rtol=0));write('Budget',budget.drop(columns='Currency'))
    impact=[]
    for _,r in budget.iterrows():
        for component,delta in [('Net sales',r.ActualSales-r.BudgetSales),('Cost of sales',r.BudgetCost-r.ActualCost),('Operating expenses',r.BudgetExpense-r.ActualExpense)]:
            impact.append([r.CurrencyKey,component,delta])
    write('BudgetImpact',pd.DataFrame(impact,columns=['CurrencyKey','Component','Impact']))
    q=rename(read_report('16_performance'),{'employee':'EmployeeKey','quarter':'Quarter','currency':'CurrencyKey','target':'Quota','actual':'Actual','met':'Met'})
    q['CurrencyKey']=q.CurrencyKey.astype(int);q['Met']=q.Met.astype(int)
    check('Stage 16 conditional quotas',len(q)==106 and q.Met.sum()==35);write('Quota',q)
    # Inventory daily movement is separate from sales and measured at product-date grain.
    inv=num(read_table('FactProductInventory',{0:'ProductKey',1:'DateKey',4:'UnitsIn',5:'UnitsOut',6:'UnitsBalance'}),['ProductKey','DateKey','UnitsIn','UnitsOut','UnitsBalance'])
    inv['Date']=pd.to_datetime(inv.DateKey.astype(str),format='%Y%m%d')
    inv['Month']=inv.Date.dt.strftime('%Y-%m')
    inv['Negative']=(inv.UnitsBalance<0).astype(int)
    check('inventory keys',not inv.duplicated(['ProductKey','DateKey']).any())
    old=read_report('05_inventory_kpis').iloc[0];latest=inv.Date.max();snap=inv[inv.Date.eq(latest)]
    check('Stage 05 inventory controls',len(inv)==old.inventory_records and inv.Negative.sum()==old.negative_balance_records and len(snap)==old.snapshot_products and (snap.UnitsBalance>0).sum()==old.positive_balance_products and latest.strftime('%Y-%m-%d')==old.latest_observed_date)
    last=inv[inv.Date.gt(latest-pd.Timedelta(days=90))]
    per=last.groupby('ProductKey').agg(days=('Date','nunique'),out=('UnitsOut','sum'),balance=('UnitsBalance','mean'))
    eligible=per[(per.days==90)&(per.balance>0)]
    turns=eligible.out/eligible.balance
    check('Stage 17 90-day final turnover',len(eligible)==606 and last.UnitsOut.sum()==0 and turns.median()==0)
    write('Inventory',pd.DataFrame([{'SnapshotDate':latest.strftime('%Y-%m-%d'),'Records':len(inv),'NegativeRecords':int(inv.Negative.sum()),'PositiveBalances':int((snap.UnitsBalance>0).sum()),'SnapshotProducts':len(snap),'AffectedKeys':int(inv.loc[inv.Negative.eq(1),'ProductKey'].nunique()),'Final90UnitsOut':int(last.UnitsOut.sum()),'Final90MedianTurns':float(turns.median()),'CoverStatus':'Undefined - no outbound activity'}]))
    pr=rename(read_report('17_negative_priority'),{'ProductKey':'ProductKey','negative_balance_records':'NegativeRecords','minimum_units_balance':'MinimumBalance','rank':'Rank','cumulative_pct':'CumulativePct'})
    independently=inv[inv.Negative.eq(1)].groupby('ProductKey').size().sort_index()
    check('Stage 17 negative priority',independently.equals(pr.set_index('ProductKey').NegativeRecords.sort_index()))
    write('InventoryPriority',pr.merge(product[['ProductKey','Product']],on='ProductKey',validate='m:1'))
    mo=inv.groupby('Month').agg(UnitsIn=('UnitsIn','sum'),UnitsOut=('UnitsOut','sum'),NegativeRecords=('Negative','sum'),Records=('Negative','size'),Days=('Date','nunique')).reset_index()
    mo['Complete']=mo.Days.eq(pd.PeriodIndex(mo.Month,freq='M').days_in_month)
    write('InventoryMonth',mo[mo.Complete].drop(columns='Complete'))
    # Selected forecasts and pricing pilots are separate scenario outputs.
    f=rename(read_report('15_forecast'),{'channel':'Channel','metric':'Metric','origin':'Origin','month':'Month','horizon':'Horizon','model':'Model','forecast':'Forecast','low':'Low','high':'High'})
    write('Forecast',f)
    sel=rename(read_report('15_selection'),{'channel':'Channel','metric':'Metric','model':'Model','wape_pct':'WAPEPercent','n':'TestMonths'})
    write('ForecastQuality',sel)
    pi=rename(read_report('14_pilot').query("selected==True"),{'sales_channel':'Channel','currency_key':'CurrencyKey','sku':'SKU','priority':'Priority','min_gain':'MinGain','break_even_reached':'BreakEven'})
    pi['BreakEven']=pi.BreakEven.astype(int);write('PricingPilot',pi)
    write('Validation',pd.DataFrame(checks,columns=['Check','Status']))
    manifest=pd.DataFrame([{'Table':p.stem,'Rows':len(pd.read_csv(p)),'SHA256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(OUT.glob('*.csv')) if p.stem!='Manifest'])
    manifest.to_csv(ROOT/'reports/tables/19_manifest.csv',index=False)
    print(f'PASS: {len(checks)} checks, {len(s):,} shared-period sales lines, {len(inv):,} inventory records.')


if __name__=='__main__':
    run()
