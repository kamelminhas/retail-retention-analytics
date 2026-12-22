"""Build a self-contained Power BI project from SQL aggregates."""
from pathlib import Path
import json,csv
p=Path(__file__).parent
root=p/'PowerBI'
base='https://developer.microsoft.com/json-schemas/fabric/'
def save(path,schema,**data):
    if schema:data={'$schema':base+schema+'/schema.json',**data}
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(data,indent=2))
save(root/'Retention.pbip','pbip/pbipProperties/1.0.0',version='1.0',artifacts=[{'report':{'path':'Retention.Report'}}],settings={'enableAutoRecovery':True})
m=root/'Retention.SemanticModel'
r=root/'Retention.Report'
save(m/'definition.pbism','item/semanticModel/definitionProperties/1.0.0',version='1.0',settings={})
rows=list(csv.DictReader((p/'cohorts.csv').open()))
cols=list(rows[0])
columns=[dict(name=k,dataType='string' if i<2 else 'int64',sourceColumn=k,summarizeBy='none' if i<2 else 'sum') for i,k in enumerate(cols)]
expr='#table(type table ['+', '.join(k+' = '+('text' if i<2 else 'Int64.Type') for i,k in enumerate(cols))+'], {\n'+',\n'.join('{'+', '.join(json.dumps(row[k]) if i<2 else str(int(row[k])) for i,k in enumerate(cols))+'}' for row in rows)+'\n})'
measures=[dict(name=k,expression=v,formatString=f) for k,v,f in [
('New customers','SUM(Cohorts[Acquired])','#,0'),
('30 day repeat','DIVIDE(SUM(Cohorts[Buyers30]), [New customers])','0.0%'),
('90 day repeat','DIVIDE(SUM(Cohorts[Buyers90]), [New customers])','0.0%'),
('Repeat dollars per customer','DIVIDE(SUM(Cohorts[RepeatCents90]), 100 * [New customers])','$#,0.00'),
('90 day sales','SUM(Cohorts[Cents90]) / 100','$#,0.00')]]
table=dict(name='Cohorts',columns=columns,measures=measures,partitions=[dict(name='Cohorts',mode='import',source=dict(type='m',expression=expr.splitlines()))])
save(m/'model.bim',None,name='Retention',compatibilityLevel=1567,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',tables=[table]))
save(r/'definition.pbir','item/report/definitionProperties/2.0.0',version='4.0',datasetReference=dict(byPath=dict(path='../Retention.SemanticModel')))
d=r/'definition'
def write(path,schema,**data): save(d/path,'item/report/definition/'+schema,**data)
write('version.json','versionMetadata/1.0.0',version='2.0.0')
write('report.json','report/2.1.0',themeCollection=dict(baseTheme=dict(name='CY24SU10',type='SharedResources',reportVersionAtImport='5.60')))
page='cd901997000000000001'
write('pages/pages.json','pagesMetadata/1.0.0',pageOrder=[page],activePageName=page)
folder=Path('pages')/page
write(folder/'page.json','page/2.0.0',name=page,displayName='CDNOW | Customer retention',width=1280,height=720,displayOption='FitToPage')
def proj(name):
    kind='Column' if name in cols else 'Measure'
    return dict(field={kind:dict(Expression=dict(SourceRef=dict(Entity='Cohorts')),Property=name)},queryRef='Cohorts.'+name)
def lit(x):return dict(expr=dict(Literal=dict(Value=x)))
for i,(title,cat,values) in enumerate([
 ('Repeat purchase rate by first-day basket','Basket',['30 day repeat','90 day repeat']),
 ('Repeat revenue per new customer through day 90','Basket',['Repeat dollars per customer']),
 ('Repeat purchase rate by first purchase month','Cohort',['30 day repeat','90 day repeat']),
 ('New customers by first-day basket','Basket',['New customers'])]):
    name=f'{i+1:020x}'
    query=dict(queryState=dict(Category=dict(projections=[dict(**proj(cat),active=True)]),Y=dict(projections=list(map(proj,values)))))
    obj=dict(title=[dict(properties=dict(show=lit('true'),text=lit("'"+title+"'")))])
    write(folder/'visuals'/name/'visual.json','visualContainer/2.1.0',name=name,position=dict(x=20+630*(i%2),y=15+350*(i//2),width=610,height=335,z=i,tabOrder=i),visual=dict(visualType='clusteredColumnChart',query=query,visualContainerObjects=obj))
