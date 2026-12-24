"""Small independent fixtures. No generated test results enter the project."""
from importlib import import_module
from tempfile import TemporaryDirectory
from pathlib import Path
import pandas as pd
import numpy as np

m=import_module('17_inventory')
days=pd.date_range('2020-01-01',periods=365)
def item(k,balance,out):
    return pd.DataFrame(dict(ProductKey=k,MovementDate=days,UnitsIn=out,UnitsOut=out,UnitsBalance=balance))

x=pd.concat([item(1,20,2),item(2,30,0),item(3,14,1),item(4,4,1).iloc[:-1],
             item(5,2,1).drop(index=350),item(6,0,1),item(7,-2,1)],ignore_index=True)
a=m.window(m.prepare(x),90).set_index('ProductKey')
assert a.loc[1,'turns']==9 and a.loc[1,'cover_days']==10
assert a.status.tolist()==['7 to <14','No issues','14 to <30','No snapshot','Incomplete','Zero','Negative']
assert np.isnan(a.loc[7,'turns']) and np.isnan(a.loc[2,'cover_days'])
try:
    m.prepare(pd.concat([x,x.iloc[:1]]))
except ValueError:
    pass
else:
    raise AssertionError('Duplicate grain accepted')
with TemporaryDirectory() as tmp:
    m.ROOT=m.OUT=m.FIG=Path(tmp)
    x.loc[1,'UnitsBalance']=19
    m.detail(x)
    assert len(pd.read_csv(m.OUT/'17_exceptions.csv'))==3
    assert pd.read_csv(m.OUT/'17_episodes.csv').consecutive_days.tolist()==[365]
print('Fixture checks passed')
