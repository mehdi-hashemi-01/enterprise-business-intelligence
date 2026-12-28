"""Validate prepared data, model payload, relationships, and report field references."""
from pathlib import Path
import base64
import hashlib
import json
import re
import zlib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
POWER = ROOT / 'powerbi'
DATA = POWER / 'data'
results = []


def check(name, condition):
    results.append((name, 'PASS' if bool(condition) else 'FAIL'))
    if not condition:
        raise AssertionError(name)


def run():
    model = json.loads((POWER / 'EnterpriseBI.SemanticModel/model.bim').read_text(encoding='utf-8'))['model']
    manifest = pd.read_csv(ROOT / 'reports/tables/19_manifest.csv')
    tables, frames = {}, {}
    for table in model['tables']:
        name = table['name']
        tables[name] = {k: {x['name'] for x in table.get(k, [])} for k in ['columns','measures']}
        path = DATA / (name + '.csv')
        frames[name] = pd.read_csv(path, keep_default_na=False)
        entry = manifest.loc[manifest.Table.eq(name)].iloc[0]
        check(f'{name}: manifest', len(frames[name]) == entry.Rows and hashlib.sha256(path.read_bytes()).hexdigest() == entry.SHA256)
        expression = '\n'.join(table['partitions'][0]['source']['expression'])
        chunks = re.findall(r'"([A-Za-z0-9+/=]+)"', expression.split('Source = Csv.Document')[0])
        check(f'{name}: embedded M payload', zlib.decompress(base64.b64decode(''.join(chunks)), -15) == path.read_bytes())
    for rel in model['relationships']:
        a, b = rel['fromTable'], rel['toTable']
        f, t = frames[a][rel['fromColumn']], frames[b][rel['toColumn']]
        check(f'{a} -> {b}: unique parent and no orphan keys', t.is_unique and f.isin(t).all())
    check('Historical source reconciliation checks', frames['Validation'].Status.eq('PASS').all() and len(frames['Validation']) == 29)
    s = frames['Sales']; u = s[s.CurrencyKey.eq(100)]
    check('USD shared-period net sales', abs(u.NetSales.sum() - 71321352.4819) < .01)
    check('USD shared-period gross profit', abs(u.GrossProfit.sum() - 6140541.266) < .01)
    check('USD shared-period distinct orders and units', u.OrderKey.nunique() == 15382 and u.Units.sum() == 173288)
    check('Quota scenario groups', len(frames['Quota']) == 106 and frames['Quota'].Met.sum() == 35)
    check('Inventory final 90-day throughput', frames['Inventory'].Final90UnitsOut.iloc[0] == 0)
    pages = POWER / 'EnterpriseBI.Report/definition/pages'
    meta = json.loads((pages/'pages.json').read_text(encoding='utf-8'))
    check('Eight report pages', len(meta['pageOrder']) == 8)
    catalog = pd.read_csv(POWER / '19_visual_catalog.csv')
    visual_ids = {path.parent.name for path in pages.glob('*/visuals/*/visual.json')}
    check('Visual catalog matches all report files', visual_ids == set(catalog['Visual ID']) and len(visual_ids) == len(catalog))
    check('Unique measure names', len({m.casefold() for t in tables.values() for m in t['measures']}) == 74)
    pilots = frames['PricingPilot'].query('CurrencyKey == 100')
    check('USD reseller pricing pilot', len(pilots) == 10 and pilots.BreakEven.sum() == 8 and abs(pilots.MinGain.sum() - 466218.626632) < .01)
    check('USD channel contributions', abs(u.loc[u.Channel.eq('Internet'),'NetSales'].sum()/u.NetSales.sum() - .1906) < .00005 and abs(u.loc[u.Channel.eq('Internet'),'GrossProfit'].sum()/u.GrossProfit.sum() - .9146) < .00005)
    for name in meta['pageOrder']:
        page = json.loads((pages/name/'page.json').read_text(encoding='utf-8'))
        for path in sorted((pages/name/'visuals').glob('*/visual.json')):
            visual = json.loads(path.read_text(encoding='utf-8'))
            position = visual['position']
            valid = position['x'] >= 0 and position['y'] >= 0 and position['x'] + position['width'] <= page['width'] and position['y'] + position['height'] <= page['height']
            for role in visual['visual'].get('query', {}).get('queryState', {}).values():
                for projection in role['projections']:
                    kind, ref = next(iter(projection['field'].items()))
                    entity = ref['Expression']['SourceRef']['Entity']
                    valid &= ref['Property'] in tables[entity]['columns' if kind == 'Column' else 'measures']
            check(f'{name}/{visual["name"]}: bounds and fields', valid)
    report = ROOT / 'reports/tables/19_model_quality.csv'
    pd.DataFrame(results, columns=['Check','Status']).to_csv(report, index=False)
    print(f'PASS: {len(results)} offline structural and reconciliation checks. Power BI runtime not tested.')


if __name__ == '__main__':
    run()
