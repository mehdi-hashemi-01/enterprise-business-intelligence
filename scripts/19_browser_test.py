"""Optional offline UI checks. Requires Playwright and a Chromium executable."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PAGES = ['overview','commercial','customers','geo','finance','budget','inventory','planning']


def run():
    sales = pd.read_csv(ROOT/'powerbi/data/Sales.csv')
    sales = sales.merge(pd.read_csv(ROOT/'powerbi/data/Currency.csv'),on='CurrencyKey')
    counts = []
    with sync_playwright() as engine:
        binary = os.environ.get('CHROMIUM_PATH')
        browser = engine.chromium.launch(executable_path=binary,headless=True)
        tab = browser.new_page(viewport={'width':1440,'height':900})
        errors=[]
        tab.on('pageerror',lambda e:errors.append(str(e)))
        tab.goto((ROOT/'powerbi/preview/ExecutiveDashboard.html').as_uri())
        def visit(name):
            tab.locator(f'button[data-page="{name}"]').click()
            tab.evaluate("() => new Promise(done => requestAnimationFrame(()=>requestAnimationFrame(done)))")
            body=tab.locator('#content').inner_text()
            assert 'undefined' not in body.replace('Cover undefined','') and 'NaN' not in body and len(body)>40
            assert tab.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), name
            assert tab.evaluate("Array.from(document.querySelectorAll('canvas')).every(c=>c.width>0 && c.height>0 && c.getContext('2d').getImageData(0,0,c.width,c.height).data.some(x=>x>0))"),name
            return body
        for width in [1440,390]:
            tab.set_viewport_size({'width':width,'height':900})
            for name in PAGES:
                body=visit(name)
                counts.append([name,str(width)+'px','Rendered','PASS'])
                if name=='overview':
                    assert '71.32M' in body and '91.46%' in body
                if name=='planning':
                    assert '8 of 10' in body and '6.32%' in body
        tab.set_viewport_size({'width':1440,'height':900})
        visit('overview')
        for period in ['full','2012','2013']:
            tab.select_option('#period',period)
            sample = sales if period=='full' else sales[sales.Date.str[:7].between(period+'-01',period+'-10')]
            for currency in ['USD','CAD','AUD','EUR','GBP','DEM','FRF']:
                tab.select_option('#currency',currency)
                for channel in ['All channels','Internet','Reseller']:
                    tab.select_option('#channel',channel)
                    subset = sample[sample.Currency.eq(currency)]
                    if channel!='All channels':
                        subset=subset[subset.Channel.eq(channel)]
                    if subset.empty:
                        assert 'No observed sales group' in tab.locator('#content').inner_text()
                    else:
                        assert tab.locator('.kpi .value').nth(3).inner_text()==f'{subset.OrderKey.nunique():,}'
                        rows=tab.locator('tbody tr').all_inner_texts()
                        for ch,group in subset.groupby('Channel'):
                            row=next(x for x in rows if x.startswith(ch))
                            assert f'{group.NetSales.sum():,.2f}' in row
                            assert f'{group.GrossProfit.sum():,.2f}' in row
                    counts.append(['overview',period,currency+' '+channel,'PASS'])
        tab.locator('#reset').click()
        for m in ['GrossProfit','Units','Orders','NetSales']:
            tab.select_option('#metric',m)
            assert tab.locator('#metric').input_value()==m
            counts.append(['overview','Trend selection',m,'PASS'])
        visit('budget')
        tab.select_option('#currency','EUR')
        assert tab.locator('.kpi .value').all_inner_texts()==['—']*4
        counts.append(['budget','EUR','Missing budget','PASS'])
        tab.locator('#reset').click()
        assert '71.32M' in visit('overview')
        assert not errors,errors
        counts.append(['overview','USD','Reset','PASS'])
        browser.close()
    pd.DataFrame(counts,columns=['Page','Scope','Test','Status']).to_csv(ROOT/'reports/tables/19_browser_checks.csv',index=False)
    print(f'{len(counts)} browser checks passed.')


if __name__=='__main__':
    run()
