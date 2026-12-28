"""Generate portable PBIP/PBIR, TMSL model, M queries and DAX reference."""
from pathlib import Path
import json
import base64
import zlib
import uuid
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
POWER=ROOT/'powerbi'
DATA=POWER/'data'
NAME='EnterpriseBI'
REPORT=POWER/(NAME+'.Report')
MODEL=POWER/(NAME+'.SemanticModel')
SCHEMA='https://developer.microsoft.com/json-schemas/fabric/item/'
NAVY='#17354A'
TEAL='#087F81'
WHITE='#FFFFFF'
BG='#F1F5F7'
MONEY='#,0.00;(#,0.00);0.00'
INTEGER='#,0;(#,0);0'
PERCENT='0.00%;(0.00%);0.00%'
DECIMAL='#,0.00'
measures={}
relations=[]
visuals=[]
tables={}


def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')


def stable(s):
    return str(uuid.uuid5(uuid.NAMESPACE_URL,'enterprise-bi-stage19:'+s))


def field(table,name,kind='Column'):
    return {kind:{'Expression':{'SourceRef':{'Entity':table}},'Property':name}}


def col(table,name):
    return (table,name,'Column')


def met(table,name):
    return (table,name,'Measure')


def rel(fact,field_name,dim,dim_field=None):
    relations.append({'name':stable(fact+'.'+field_name+'->'+dim),'fromTable':fact,'fromColumn':field_name,
                      'toTable':dim,'toColumn':dim_field or field_name,'crossFilteringBehavior':'oneDirection','fromCardinality':'many','toCardinality':'one'})


def add(table,name,expr,fmt=INTEGER):
    measures.setdefault(table,[]).append({'name':name,'expression':expr,'formatString':fmt,'lineageTag':stable(table+'.'+name)})
    return met(table,name)


def scoped(table,expr):
    # No currency selection intentionally uses USD. Multi-selection returns blank.
    return ("IF(HASONEVALUE('Currency'[CurrencyKey]), "+expr+
            ", IF(NOT ISFILTERED('Currency'), CALCULATE("+expr+
            ", 'Currency'[Currency] = \"USD\"), BLANK()))")


def total(table,name,column,fmt=INTEGER,currency=False,extra=''):
    expr=f"SUM('{table}'[{column}])"
    if extra:expr=f'CALCULATE({expr}, {extra})'
    return add(table,name,scoped(table,expr) if currency else expr,fmt)


def define_measures():
    add('Currency','Selected currency','IF(HASONEVALUE(\'Currency\'[CurrencyKey]), SELECTEDVALUE(\'Currency\'[Currency]), IF(NOT ISFILTERED(\'Currency\'), "USD", "Select one currency"))','')
    for name,field_name,fmt in [('Net sales','NetSales',MONEY),('Product cost','ProductCost',MONEY),('Product gross profit','GrossProfit',MONEY),('Units sold','Units',INTEGER),('Discount amount','Discount',MONEY),('Extended sales','Extended',MONEY)]:
        total('Sales',name,field_name,fmt,True)
    for name,expr in [('Orders',"DISTINCTCOUNT('Sales'[OrderKey])"),('Active channel-buyers',"DISTINCTCOUNT('Sales'[BuyerKey])"),('Sales lines',"COUNTROWS('Sales')")]:
        add('Sales',name,scoped('Sales',expr))
    for name,expr,fmt in [('Product gross margin','DIVIDE([Product gross profit],[Net sales])',PERCENT),('Order value','DIVIDE([Net sales],[Orders])',MONEY),('Profit per order','DIVIDE([Product gross profit],[Orders])',MONEY),('Average selling price','DIVIDE([Net sales],[Units sold])',MONEY),('Units per order','DIVIDE([Units sold],[Orders])',DECIMAL),('Discount rate','DIVIDE([Discount amount],[Extended sales])',PERCENT),('Monthly net sales',"CALCULATE([Net sales], KEEPFILTERS('Date'[FullMonth] = 1))",MONEY),('Monthly units',"CALCULATE([Units sold], KEEPFILTERS('Date'[FullMonth] = 1))",INTEGER)]:
        add('Sales',name,expr,fmt)
    add('Sales','Channel sales share',"DIVIDE([Net sales], CALCULATE([Net sales], REMOVEFILTERS('Channel')))",PERCENT)
    add('Sales','Channel profit share',"VAR AllGP = CALCULATE([Product gross profit], REMOVEFILTERS('Channel')) RETURN IF(AllGP > 0, DIVIDE([Product gross profit], AllGP))",PERCENT)
    total('Buyers','Observed buyers','ObservedBuyers')
    total('Buyers','Repeat buyers','RepeatBuyers')
    add('Buyers','Observed repeat rate','DIVIDE([Repeat buyers],[Observed buyers])',PERCENT)
    total('Repeat','Eligible buyers','Eligible')
    total('Repeat','Second orders','Repeat')
    add('Repeat','Eligible repeat rate','IF(HASONEVALUE(\'Repeat\'[HorizonDays]),DIVIDE([Second orders],[Eligible buyers]),BLANK())',PERCENT)
    add('Repeat','180-day repeat rate',"CALCULATE([Eligible repeat rate], 'Repeat'[HorizonDays]=180)",PERCENT)
    total('Segment','Buyer currency profiles','Profiles',INTEGER,True)
    total('Segment','Lifetime recorded sales','NetSales',MONEY,True)
    total('Segment','Lifetime product profit','GrossProfit',MONEY,True)
    for name,field_name in [('Financial net sales','NetSales'),('Financial gross profit','GrossProfit'),('Operating expenses','OperatingExpenses'),('Operating profit','OperatingProfit'),('Net income','NetIncome')]:
        total('Finance',name,field_name,MONEY,True)
        add('Finance','Latest '+name.lower(),f"CALCULATE([{name}], 'Finance'[Block]=3)",MONEY)
    add('Finance','Operating margin','DIVIDE([Operating profit],[Financial net sales])',PERCENT)
    add('Finance','Latest operating margin',"CALCULATE([Operating margin], 'Finance'[Block]=3)",PERCENT)
    add('Finance','Net margin','DIVIDE([Net income],[Financial net sales])',PERCENT)
    add('Finance','Expense ratio','DIVIDE([Operating expenses],[Financial net sales])',PERCENT)
    total('Department','Latest department expense','Expense',MONEY,True,"'Department'[Block]=3")
    for name,f in [('Matched actual profit','ActualProfit'),('Matched budget profit','BudgetProfit'),('Profit variance','ProfitGap')]:
        total('Budget',name,f,MONEY,True)
    add('Budget','Budget attainment','DIVIDE([Matched actual profit],[Matched budget profit])',PERCENT)
    total('BudgetImpact','Profit impact','Impact',MONEY,True)
    total('Quota','Conditional actual','Actual',MONEY,True)
    total('Quota','Conditional quota','Quota',MONEY,True)
    add('Quota','Conditional attainment','DIVIDE([Conditional actual],[Conditional quota])',PERCENT)
    add('Quota','Eligible employee quarters',scoped('Quota',"COUNTROWS('Quota')"))
    total('Quota','Met employee quarters','Met',INTEGER,True)
    for name,f in [('Inventory observations','Records'),('Negative records','NegativeRecords'),('Positive snapshot balances','PositiveBalances'),('Snapshot products','SnapshotProducts'),('Affected product keys','AffectedKeys'),('Final 90-day units out','Final90UnitsOut')]:
        total('Inventory',name,f)
    total('Inventory','Median 90-day turns','Final90MedianTurns',DECIMAL)
    add('Inventory','Negative observation rate','DIVIDE([Negative records],[Inventory observations])',PERCENT)
    total('InventoryMonth','Received units','UnitsIn')
    total('InventoryMonth','Issued units','UnitsOut')
    add('InventoryMonth','Monthly negative rate',"DIVIDE(SUM('InventoryMonth'[NegativeRecords]),SUM('InventoryMonth'[Records]))",PERCENT)
    total('InventoryPriority','Negative history','NegativeRecords')
    add('InventoryPriority','Top 10 exception counts',"CALCULATE([Negative history], KEEPFILTERS('InventoryPriority'[Rank] <= 10))")
    add('Forecast','Projected units',"IF(HASONEVALUE('Forecast'[Channel]) && HASONEVALUE('Forecast'[Month]), CALCULATE(SUM('Forecast'[Forecast]), 'Forecast'[Metric]=\"Units\"))")
    add('Forecast','Projected USD sales',"IF(HASONEVALUE('Forecast'[Channel]) && HASONEVALUE('Forecast'[Month]), CALCULATE(SUM('Forecast'[Forecast]), 'Forecast'[Metric]=\"USD sales\"))",MONEY)
    add('ForecastQuality','Holdout WAPE',"IF(HASONEVALUE('ForecastQuality'[Channel]) && HASONEVALUE('ForecastQuality'[Metric]), DIVIDE(MAX('ForecastQuality'[WAPEPercent]),100))",PERCENT)
    total('PricingPilot','Modeled minimum gain','MinGain',MONEY,True)
    add('PricingPilot','Pilot candidates',scoped('PricingPilot',"COUNTROWS('PricingPilot')"))
    add('Validation','Passed checks',"COUNTROWS(FILTER('Validation','Validation'[Status]=\"PASS\"))")


def power_query(path,df):
    # M uses raw DEFLATE, so no machine-specific files or external credentials.
    raw=path.read_bytes()
    compressor=zlib.compressobj(9,zlib.DEFLATED,-15)
    compressed=compressor.compress(raw)+compressor.flush()
    encoded=base64.b64encode(compressed).decode('ascii')
    chunks=[encoded[i:i+16000] for i in range(0,len(encoded),16000)]
    types=[]
    cols=[]
    date_cols={'Date':{'Date'},'Sales':{'Date'}}
    for name in df.columns:
        series=df[name]
        if name in date_cols.get(path.stem,set()):
            typ,mt='dateTime','type date'
        elif pd.api.types.is_integer_dtype(series):
            typ,mt='int64','Int64.Type'
        elif pd.api.types.is_numeric_dtype(series):
            typ,mt='double','type number'
        else:
            typ,mt='string','type text'
        types.append('{'+json.dumps(name)+', '+mt+'}')
        cols.append({'name':name,'dataType':typ,'sourceColumn':name,'summarizeBy':'none','lineageTag':stable(path.stem+'.'+name)})
    expression=['let','    Payload = Text.Combine({']+['        "'+x+'"'+(',' if i<len(chunks)-1 else '') for i,x in enumerate(chunks)]+[
        '    }),',
        '    Source = Csv.Document(Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Columns='+str(len(cols))+', Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        '    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
        '    Typed = Table.TransformColumnTypes(Headers, {'+', '.join(types)+'}, "en-US")','in','    Typed']
    return cols,expression


def build_model():
    define_measures()
    for fact in ['Sales','Segment','Finance','Department','Budget','BudgetImpact','Quota','PricingPilot']:
        rel(fact,'CurrencyKey','Currency')
    for fact in ['Sales','Buyers','Repeat','Segment','Forecast','ForecastQuality','PricingPilot']:
        rel(fact,'Channel','Channel')
    rel('Sales','Date','Date');rel('Sales','TerritoryKey','Territory');rel('Sales','ProductKey','Product')
    for p in sorted(DATA.glob('*.csv')):
        df=pd.read_csv(p,keep_default_na=False)
        # Numeric CSV columns are inferred from their content, dates are explicitly typed.
        columns,expression=power_query(p,df)
        table={'name':p.stem,'lineageTag':stable(p.stem),'columns':columns,'partitions':[{'name':p.stem,'mode':'import','source':{'type':'m','expression':expression}}]}
        if p.stem in measures:table['measures']=measures[p.stem]
        if p.stem in ['Currency','Channel','Date','Product','Territory']:
            key={'Currency':'CurrencyKey','Channel':'Channel','Date':'Date','Product':'ProductKey','Territory':'TerritoryKey'}[p.stem]
            next(c for c in columns if c['name']==key)['isKey']=True
        tables[p.stem]=table
    for relationship in relations:
        assert relationship['fromTable'] in tables and relationship['toTable'] in tables
    model={'name':NAME,'compatibilityLevel':1600,'model':{'culture':'en-US','sourceQueryCulture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','tables':list(tables.values()),'relationships':relations,'annotations':[{'name':'PBI_QueryOrder','value':json.dumps(list(tables))},{'name':'__PBI_TimeIntelligenceEnabled','value':'0'}]}}
    dump(MODEL/'model.bim',model)
    dump(MODEL/'definition.pbism',{'$schema':SCHEMA+'semanticModel/definitionProperties/1.0.0/schema.json','version':'1.0','settings':{}})
    # DAX and M references for manual PBIX setup if a Desktop build cannot open PBIP.
    dax=['// Stage 19 measures. Add each to the indicated home table.']
    mdir=POWER/'power_query';mdir.mkdir(exist_ok=True)
    for table in tables.values():
        p=table['partitions'][0]['source']['expression']
        (mdir/(table['name']+'.m')).write_text('\n'.join(p)+'\n',encoding='utf-8')
        for m in table.get('measures',[]):
            dax.extend(['',f"// Home table: {table['name']} | Format: {m['formatString']}",m['name']+' = '+m['expression']])
    (POWER/'19_measures.dax').write_text('\n'.join(dax)+'\n',encoding='utf-8')
    pd.DataFrame(relations).to_csv(POWER/'19_relationships.csv',index=False)


def literal(x):
    if isinstance(x,bool):value=str(x).lower()
    elif isinstance(x,(int,float)):value=str(x)+'D'
    else:value="'"+str(x).replace("'","''")+"'"
    return {'expr':{'Literal':{'Value':value}}}


def solid(color):
    return {'solid':{'color':literal(color)}}


def title_obj(title):
    return {'title':[{'properties':{'show':literal(True),'text':literal(title),'fontColor':solid(NAVY),'fontSize':literal(13),'bold':literal(True)}}],
            'background':[{'properties':{'show':literal(True),'color':solid(WHITE),'transparency':literal(0)}}]}


def projection(spec):
    table,name,kind=spec
    return {'field':field(table,name,kind),'queryRef':table+'.'+name,'nativeQueryRef':name,'active':True}


def visual(page,typ,title,x,y,w,h,roles=None,objects=None):
    vp=page/'visuals'
    name=stable(str(page.name)+title+str(x)+str(y)).replace('-','')[:20]
    obj={'$schema':SCHEMA+'report/definition/visualContainer/2.0.0/schema.json','name':name,'position':{'x':x,'y':y,'z':len(visuals),'width':w,'height':h,'tabOrder':len(visuals)},'visual':{'visualType':typ,'drillFilterOtherVisuals':True}}
    if roles:
        obj['visual']['query']={'queryState':{role:{'projections':[projection(s) for s in fields]} for role,fields in roles.items()}}
    if typ=='lineChart' and roles and 'Category' in roles:
        obj['visual']['query']['sortDefinition']={'sort':[{'field':field(*roles['Category'][0]),'direction':'Ascending'}],'isDefaultSort':False}
    if objects:obj['visual']['objects']=objects
    if typ!='textbox':
        obj['visual']['visualContainerObjects']=title_obj(title)
        if h<=70:
            obj['visual']['visualContainerObjects']['title'][0]['properties']['fontSize']=literal(10)
        if typ=='card':
            obj['visual']['objects']={'labels':[{'properties':{'fontSize':literal(16 if h<=70 else 25),'color':solid(TEAL)}}],'categoryLabels':[{'properties':{'show':literal(False)}}]}
    dump(vp/name/'visual.json',obj)
    bindings=' | '.join(role+' = '+', '.join(t+'['+n+']' for t,n,_ in fields) for role,fields in (roles or {}).items())
    visuals.append((page.name,title,name,typ,bindings,x,y,w,h))
    return name


def textbox(page,text,x,y,w,h,size=13,color=NAVY):
    return visual(page,'textbox',text,x,y,w,h,objects={'general':[{'properties':{'paragraphs':[{'textRuns':[{'value':text,'textStyle':{'fontFamily':'Segoe UI','fontSize':str(size)+'pt','color':color,'fontWeight':'bold' if size>16 else 'normal'}}]}]}}]})


def card(page,title,measure,x,y,w=260,h=112):
    return visual(page,'card',title,x,y,w,h,{'Values':[measure]})


def slicer(page,title,spec,x,y,w=260,h=100):
    return visual(page,'slicer',title,x,y,w,h,{'Values':[spec]},objects={'selection':[{'properties':{'singleSelect':literal(True)}}],'data':[{'properties':{'mode':literal('Dropdown')}}]})


def chart(page,typ,title,category,values,x,y,w,h,series=None):
    roles={'Category':[category],'Y':values}
    if series:roles['Series']=[series]
    return visual(page,typ,title,x,y,w,h,roles)


def table(page,title,fields,x,y,w,h):
    return visual(page,'tableEx',title,x,y,w,h,{'Values':fields})


def cards(page,items,y=178):
    for i,(title,measure) in enumerate(items):
        card(page,title,measure,24+i*350,y,330,118)


def make_page(id,name,subtitle,currency=True,channel=True):
    p=REPORT/'definition/pages'/id
    dump(p/'page.json',{'$schema':SCHEMA+'report/definition/page/2.0.0/schema.json','name':id,'displayName':name,'displayOption':'FitToPage','height':900,'width':1440,
                         'objects':{'background':[{'properties':{'color':solid(BG),'transparency':literal(0)}}]}})
    textbox(p,name,24,10,1390,50,25)
    textbox(p,subtitle,24,64,1390,44,12)
    pos=24
    if currency:
        slicer(p,'Recorded currency',col('Currency','Currency'),pos,114,270,62)
        card(p,'Currency in use',met('Currency','Selected currency'),310,114,270,62);pos=600
    if channel:slicer(p,'Sales channel',col('Channel','Channel'),pos,114,270,62)
    return p


def build_report():
    # Core visuals only: native cards, line/column/bar charts, tables and slicers.
    def s(n):return met('Sales',n)
    def b(n):return met('Buyers',n)
    def f(n):return met('Finance',n)
    def i(n):return met('Inventory',n)
    page_ids=[]
    def page(id,name,sub,currency=True,channel=True):
        page_ids.append(id);return make_page(id,name,sub,currency,channel)
    x=page('overview','Executive overview','29 Dec 2010 – 29 Nov 2013 | Default USD | Channel shares use both channels within the selected period and currency.')
    slicer(x,'Sales window (clear for full period)',col('Date','SalesWindow'),900,114,514,62)
    cards(x,[('Recorded net sales',s('Net sales')),('Product gross profit',s('Product gross profit')),('Product gross margin',s('Product gross margin')),('Distinct orders',s('Orders'))])
    chart(x,'lineChart','Net sales • complete shared months only',col('Date','Month'),[s('Monthly net sales')],24,310,900,330,col('Channel','Channel'))
    chart(x,'clusteredBarChart','Product profit by channel',col('Channel','Channel'),[s('Product gross profit')],944,310,470,330)
    table(x,'Channel scorecard',[col('Channel','Channel'),s('Net sales'),s('Channel sales share'),s('Units sold'),s('Orders'),s('Product gross profit'),s('Product gross margin'),s('Channel profit share')],24,658,1390,218)
    x=page('commercial','Commercial performance','Shared-period transaction grain | Filter channel, currency, product or month. Distinct order counts remain valid.')
    slicer(x,'Category',col('Product','Category'),900,114,245,62)
    slicer(x,'Month',col('Date','Month'),1160,114,254,62)
    cards(x,[('Units sold',s('Units sold')),('Average selling price',s('Average selling price')),('Profit per order',s('Profit per order')),('Discount rate',s('Discount rate'))])
    chart(x,'clusteredBarChart','Sales by category',col('Product','Category'),[s('Net sales')],24,310,680,330,col('Channel','Channel'))
    chart(x,'clusteredBarChart','Product gross profit by category',col('Product','Category'),[s('Product gross profit')],724,310,690,330,col('Channel','Channel'))
    table(x,'Product scorecard',[col('Product','SKU'),col('Product','Product'),s('Net sales'),s('Units sold'),s('Product gross profit'),s('Product gross margin')],24,658,1390,218)
    x=page('customers','Customer performance','All observed channel history | Buyer counts and repeat rates ignore currency; RFM profiles use the selected currency.')
    cards(x,[('Observed buyers',b('Observed buyers')),('Repeat buyers',b('Repeat buyers')),('Observed repeat rate',b('Observed repeat rate')),('Eligible 180-day repeat',met('Repeat','180-day repeat rate'))])
    chart(x,'lineChart','Second purchase within eligible window',col('Repeat','HorizonDays'),[met('Repeat','Eligible repeat rate')],24,310,690,330,col('Channel','Channel'))
    chart(x,'clusteredBarChart','RFM segment gross profit • recorded currency',col('Segment','Segment'),[met('Segment','Lifetime product profit')],734,310,680,330,col('Channel','Channel'))
    table(x,'Buyer-currency profile results',[col('Segment','Segment'),col('Channel','Channel'),met('Segment','Buyer currency profiles'),met('Segment','Lifetime recorded sales'),met('Segment','Lifetime product profit')],24,658,1390,218)
    x=page('geography','Geographic performance','Shared sales period | Transaction territory, not shipping destination. Currency default is USD.')
    slicer(x,'Country',col('Territory','Country'),900,114,245,62)
    slicer(x,'Territory',col('Territory','Territory'),1160,114,254,62)
    cards(x,[('Net sales',s('Net sales')),('Product gross profit',s('Product gross profit')),('Units sold',s('Units sold')),('Active channel-buyers',s('Active channel-buyers'))])
    chart(x,'clusteredBarChart','Recorded sales by country',col('Territory','Country'),[s('Net sales')],24,310,690,330,col('Channel','Channel'))
    chart(x,'clusteredBarChart','Product gross margin by territory',col('Territory','Territory'),[s('Product gross margin')],734,310,680,330,col('Channel','Channel'))
    table(x,'Territory drill-down',[col('Territory','Territory'),col('Channel','Channel'),s('Net sales'),s('Units sold'),s('Product gross profit'),s('Product gross margin')],24,658,1390,218)
    x=page('finance','Financial performance','Financial posting blocks, not calendar years | Cards and cost view: Block 3 (28 Dec 2012 – 28 Dec 2013).',True,False)
    cards(x,[('Latest financial net sales',f('Latest financial net sales')),('Latest operating profit',f('Latest operating profit')),('Latest operating margin',f('Latest operating margin')),('Latest net income',f('Latest net income'))])
    chart(x,'lineChart','Operating and net margin by block',col('Finance','Block'),[f('Operating margin'),f('Net margin')],24,310,680,330)
    chart(x,'clusteredBarChart','Latest operating profit by organization',col('Finance','OrganizationName'),[f('Latest operating profit')],724,310,690,330)
    chart(x,'clusteredBarChart','Latest operating expense by department',col('Department','DepartmentGroupName'),[met('Department','Latest department expense')],24,655,680,220)
    table(x,'Financial statement by block',[col('Finance','Block'),f('Financial net sales'),f('Financial gross profit'),f('Operating expenses'),f('Operating profit'),f('Net income')],724,655,690,220)
    x=page('targets','Budget and sales targets','Budget: matched lines, 29 Dec 2010 – 29 Nov 2011. Quota: conditional latest quota, assumed same currency (not certified).',True,False)
    cards(x,[(n,met('Budget',m)) for n,m in [('Matched actual profit','Matched actual profit'),('Matched budget profit','Matched budget profit'),('Operating profit gap','Profit variance'),('Budget attainment','Budget attainment')]])
    chart(x,'clusteredBarChart','Signed operating profit budget variance',col('BudgetImpact','Component'),[met('BudgetImpact','Profit impact')],24,310,680,330)
    chart(x,'lineChart','Conditional reseller quota attainment',col('Quota','Quarter'),[met('Quota','Conditional attainment')],724,310,690,330)
    table(x,'Conditional employee-quarter details',[col('Quota','Quarter'),col('Quota','EmployeeKey'),met('Quota','Conditional actual'),met('Quota','Conditional quota'),met('Quota','Conditional attainment')],24,658,1390,218)
    x=page('inventory','Inventory performance','All observed inventory history | Snapshot: 30 Jun 2014 | Final 90 days: no recorded outbound units; cover undefined.',False,False)
    cards(x,[(n,i(m)) for n,m in [('Positive snapshot balances','Positive snapshot balances'),('Historical negative records','Negative records'),('Affected product keys','Affected product keys'),('Median 90-day turns','Median 90-day turns')]])
    chart(x,'lineChart','Monthly movement • complete calendar months',col('InventoryMonth','Month'),[met('InventoryMonth','Received units'),met('InventoryMonth','Issued units')],24,310,900,330)
    chart(x,'clusteredBarChart','Top 10 negative record counts',col('InventoryPriority','ProductKey'),[met('InventoryPriority','Top 10 exception counts')],944,310,470,330)
    chart(x,'lineChart','Negative inventory record rate by month',col('InventoryMonth','Month'),[met('InventoryMonth','Monthly negative rate')],24,658,1390,218)
    x=page('planning','Forecasting and pricing','Historical forecast cutoffs differ by channel. Pricing test gains are modeled scenarios, not realized profit.',True,True)
    chart(x,'lineChart','Units forecast • 3 months after each origin',col('Forecast','Month'),[met('Forecast','Projected units')],24,190,680,320,col('Channel','Channel'))
    chart(x,'lineChart','USD sales forecast • historic planning',col('Forecast','Month'),[met('Forecast','Projected USD sales')],724,190,690,320,col('Channel','Channel'))
    table(x,'Selected models: four holdout months',[col('ForecastQuality','Channel'),col('ForecastQuality','Metric'),col('ForecastQuality','Model'),met('ForecastQuality','Holdout WAPE')],24,525,680,350)
    chart(x,'clusteredBarChart','Pricing pilot: minimum modeled gross profit improvement',col('PricingPilot','SKU'),[met('PricingPilot','Modeled minimum gain')],724,525,690,350)
    definition=REPORT/'definition'
    dump(definition/'pages/pages.json',{'$schema':SCHEMA+'report/definition/pagesMetadata/1.0.0/schema.json','pageOrder':page_ids,'activePageName':page_ids[0]})
    dump(definition/'version.json',{'$schema':SCHEMA+'report/definition/versionMetadata/1.0.0/schema.json','version':'2.0.0'})
    dump(definition/'report.json',{'$schema':SCHEMA+'report/definition/report/2.0.0/schema.json','themeCollection':{'baseTheme':{'name':'CY24SU10','reportVersionAtImport':'5.59.0','type':'SharedResources'}}})
    dump(REPORT/'definition.pbir',{'$schema':SCHEMA+'report/definitionProperties/2.0.0/schema.json','version':'4.0','datasetReference':{'byPath':{'path':'../'+MODEL.name}}})
    dump(POWER/(NAME+'.pbip'),{'$schema':'https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json','version':'1.0','artifacts':[{'report':{'path':REPORT.name}}],'settings':{'enableAutoRecovery':True}})
    dump(POWER/'EnterpriseBI-theme.json',{'name':'Enterprise BI','dataColors':[TEAL,NAVY,'#CA9843','#AC4B55','#8CA8B4','#556E7E'],'background':BG,'foreground':NAVY,'tableAccent':TEAL})
    pd.DataFrame(visuals,columns=['Page','Title','Visual ID','Visual type','Field bindings','X','Y','Width','Height']).to_csv(POWER/'19_visual_catalog.csv',index=False)
    print(f'Generated {len(page_ids)} report pages, {len(visuals)} visuals, {len(tables)} tables, {sum(len(x) for x in measures.values())} measures, {len(relations)} relationships.')


if __name__=='__main__':
    build_model()
    build_report()
