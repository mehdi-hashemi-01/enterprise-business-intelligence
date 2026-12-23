"""Generate a standalone dashboard, without external assets or requests."""
import json
from pathlib import Path
import pandas as pd


def render(folder):
    def records(key):
        return pd.read_csv(folder / ('16_' + key + '.csv')).to_json(orient='records')
    template = Path(__file__).with_name('16_dashboard.html').read_text(encoding='utf-8')
    data = {k: json.loads(records(k)) for k in ['performance', 'trade_sales', 'budget_summary']}
    content = template.replace('__DATA__', json.dumps(data).replace('<',r'\u003c'))
    (folder / '16_dashboard.html').write_text(content, encoding='utf-8')
