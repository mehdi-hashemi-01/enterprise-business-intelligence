"""Perturb holdout observations in a temporary copy and check forecast chronology."""
from pathlib import Path
from tempfile import TemporaryDirectory
import importlib.util
import pandas as pd
import numpy as np

source=Path(__file__).with_name('15_sales_forecasting.py')
spec=importlib.util.spec_from_file_location('stage15',source)
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
with TemporaryDirectory() as tmp:
    root=Path(tmp)
    mod.OUT=root/'first'
    mod.OUT.mkdir()
    mod.run()
    decisions=pd.read_csv(mod.OUT/'15_selection.csv')
    original=pd.read_csv(mod.OUT/'15_backtest.csv')
    for name in mod.FILES:
        df=pd.read_csv(mod.SRC/name)
        for row in decisions.query("metric=='Units'").itertuples():
            mask=(df.sales_channel==row.channel)&df.period_start.between(row.first_test,row.last_month)
            df.loc[mask,'units_sold']*=3
            if 'net_sales' in df:
                df.loc[mask,'net_sales']*=3
        df.to_csv(root/name,index=False)
    mod.SRC=root
    mod.OUT=root/'second'
    mod.OUT.mkdir()
    mod.checks.clear()
    mod.run()
    modified=pd.read_csv(mod.OUT/'15_backtest.csv')
    assert modified.selected.equals(original.selected)
    before=(original.split=='Selection') | (original.origin==original.groupby(['channel','metric','split']).origin.transform('min'))
    assert np.allclose(original.prediction[before],modified.prediction[before])
    assert not np.allclose(original.actual,modified.actual)
    print('PASS: model selection and all forecasts made before holdout remained unchanged.')
