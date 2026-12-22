from importlib.metadata import distribution
from pathlib import Path
import pandas as pd, sqlite3
p=Path(__file__).parent
d=pd.read_csv(distribution('lifetimes').locate_file('lifetimes/datasets/CDNOW_master.txt'),sep=r'\s+')
d.columns=['id','day','units','cents']
d.day=pd.to_datetime(d.day,format='%Y%m%d')
d.cents=(100*d.cents).round().astype(int)
print(len(d),d.duplicated().sum(),d.day.min(),d.day.max(),d.cents.sum())
age=(d.day-d.groupby('id').day.transform('min')).dt.days
assert (d.day.max()-d.groupby('id').day.min().max()).days>=90
db=sqlite3.connect(':memory:')
d.assign(day=d.day.dt.strftime('%Y-%m-%d')).to_sql('sales',db,index=False)
views,query=(p/'cohorts.sql').read_text().rsplit(';\n\nSELECT Cohort',1)
db.executescript(views+';')
a=pd.read_sql_query('SELECT Cohort'+query,db)
assert a.Acquired.sum()==d.id.nunique()==23570
for n in [30,90]:
    assert a['Buyers'+str(n)].sum()==d.id[age.between(1,n)].nunique()
assert a.Cents90.sum()==d.cents[age<=90].sum()
assert a.RepeatCents90.sum()==d.cents[age.between(1,90)].sum()
a.to_csv(p/'cohorts.csv',index=False)
for k in ['Basket','Cohort']:
    s=a.groupby(k).sum(numeric_only=True)
    s.loc['Overall']=s.sum()
    print(s.assign(rate=s.Buyers90/s.Acquired,repeat_spend=s.RepeatCents90/100/s.Acquired).to_string())
# Verify all nine grouped rows independently using pandas.
acquisition=d.groupby('id').day.min()
check=pd.DataFrame({'Cohort':acquisition.dt.strftime('%Y-%m'),
                    'Basket':d.units[age.eq(0)].groupby(d.id).sum().clip(upper=3).map({1:'1 CD',2:'2 CDs',3:'3+ CDs'}),
                    'Acquired':1})
for n in (30,90):
    check[f'Buyers{n}']=check.index.isin(d.id[age.between(1,n)]).astype(int)
for name,lo in [('Cents90',0),('RepeatCents90',1)]:
    check[name]=d.cents.where(age.between(lo,90),0).groupby(d.id).sum()
pd.testing.assert_frame_equal(a,check.groupby(['Cohort','Basket'],as_index=False).sum(),check_dtype=False)
