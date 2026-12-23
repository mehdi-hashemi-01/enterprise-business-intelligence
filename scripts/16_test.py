"""Synthetic edge cases only. All generated files stay in a temporary directory."""
from tempfile import TemporaryDirectory
from pathlib import Path
from importlib import import_module
import pandas as pd
d=import_module('16_detail')
with TemporaryDirectory() as tmp:
    d.DATA=Path(tmp)
    d.OUT=d.DATA/'out'
    def put(name,cols,rows):
        pd.DataFrame(rows,columns=cols.split()).to_csv(d.DATA/(name+'.csv'),index=False)
    put('targets','employee yr qtr quota_id quota_date target',[[i,2012,1,i,'2012-01-01',100 if i!=2 else 300] for i in range(1,6)]+[[1,2012,1,6,'2012-02-01',999]])
    put('sales','employee yr qtr currency actual',[[i,2012,1,100,120] for i in [1,2,3,4,6]]+[[3,2012,1,19,30]])
    put('finance','period org department account currency scenario amount',[['2012-01-01',1,1,1,100,'Actual',-120],['2012-01-01',1,1,1,100,'Budget',-100],['2012-01-01',1,1,2,100,'Actual',10]])
    put('quota_policy','employee yr qtr quota_id target_currency approved',[])
    put('account_policy','account sign favorable approved',[])
    d.run()
    def read(name): return pd.read_csv(d.OUT/('16_'+name+'.csv'))
    assert read('performance').empty and read('budget').variance.isna().all()
    put('quota_policy','employee yr qtr quota_id target_currency approved',[[i,2012,1,i,100 if i!=4 else 19,'YES'] for i in range(1,6)])
    put('account_policy','account sign favorable approved',[[1,-1,1,'YES']])
    d.run()
    assert read('quarters').attainment_pct.tolist()==[60]
    assert read('quarters').variance.tolist()==[-160]
    assert read('performance')['rank'].tolist()==[1,2]
    assert read('budget').variance.dropna().tolist()==[20]
    assert set(read('audit').status)=={'ELIGIBLE','MULTIPLE_CURRENCIES','NO_QUOTA','NO_SALES','CURRENCY_MISMATCH'}
    print('Synthetic checks passed')
