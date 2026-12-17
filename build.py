"""Refresh the annual series and assemble an offline HTML page. Python 3.11+."""
import csv,json,io,subprocess,base64,os,re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
os.chdir(Path(__file__).resolve().parent)
gr='https://ourworldindata.org/grapher/'
names=['solar-pv-cumulative-capacity','levelized-cost-of-energy','solar-pv-prices']
urls=[gr+n+'.csv' for n in names]+['https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv']+[gr+n+'.metadata.json' for n in names]
urls.append(gr+'population-with-un-projections.csv')
def fetch(url):
    raw=subprocess.check_output(['curl','-fsSL','--retry','3','--max-time','100',url]).decode('utf-8-sig')
    return json.loads(raw) if url.endswith('json') else csv.DictReader(io.StringIO(raw))
with ThreadPoolExecutor(5) as pool:
    cap,cost,price,power,cm,lm,pm,pop=pool.map(fetch,urls)
def unit(m,k):
    return next(v['unit'] for s,v in m['columns'].items() if s.startswith(k))
assert unit(cm,'Solar photovoltaic')=='gigawatts'
money=unit(lm,'Solar photovoltaic')
year=re.search(r'constant (\d{4}) US\$ per kilowatt-hour',money)[1]
assert unit(pm,'Solar photovoltaic')==f'constant {year} US$ per watt'
data={}
def row(c,y):
    return data.setdefault(c,{}).setdefault(int(y),[None]*5)
for r in cap:
    c=r['Code']
    if (re.fullmatch('[A-Z]{3}',c) or c in ('OWID_WRL','OWID_AFR','OWID_ASI','OWID_EUR','OWID_NAM','OWID_SAM','OWID_OCE')) and int(r['Year'])>=2010:
        row(c,r['Year'])[0]=float(r['Solar photovoltaic'])
for r in cost:
    if r['Code'] in data and r['Solar photovoltaic'] and int(r['Year'])>=2010:
        row(r['Code'],r['Year'])[4]=float(r['Solar photovoltaic'])
for r in power:
    r["iso_code"]={"World":"OWID_WRL","Africa":"OWID_AFR","Asia":"OWID_ASI","Europe":"OWID_EUR","North America":"OWID_NAM","South America":"OWID_SAM","Oceania":"OWID_OCE"}.get(r["country"],r["iso_code"])
    if r['iso_code'] in data and int(r['year'])>=2010:
        row(r['iso_code'],r['year'])[1:4]=[float(r[k]) if r[k] else None for k in ('population','solar_electricity','solar_share_elec')]
for r in pop:
    c,y=r['Code'],int(r['Year'])
    if c in data and y in data[c] and not data[c][y][1]:
        value=r['Population'] or r['Population (Projected)']
        if value: data[c][y][1]=float(value)
potential=json.loads(Path('potential.json').read_text())
assert 'TWN' in potential
prices={int(r['Year']):float(r['Solar PV module cost']) for r in price if r['Entity']=='World'}
focus=['TWN','DEU','NLD','DNK','GBR','JPN','OWID_WRL']
print({c:data[c].get(2025) for c in focus})
latest=max(y for y in data['TWN'] if all(all(x is not None for x in data[c].get(y,[None])[:4]) for c in focus))
assert latest>=2025 and len(data)>180 and max(prices)>=2025 and data['OWID_WRL'][2025][4]
assert 15<data['TWN'][2025][0]<16 and 12<data['TWN'][2025][2]<20
print(latest,len(data),[c for c in data if len(c)>3])
cities=[]
for name,lat,lon in [('台南',22.9997,120.227),('台北',25.033,121.5654),('阿姆斯特丹',52.3676,4.9041),('哥本哈根',55.6761,12.5683),('柏林',52.52,13.405)]:
    doc=json.loads(Path(f'resources/{lat},{lon}.json').read_text())
    meta=doc['inputs']
    assert meta['pv_module']==dict(technology='c-Si',peak_power=10,system_loss=14)
    assert meta['meteo_data']['radiation_db']=='PVGIS-ERA5'
    m=[r['E_m'] for r in doc['outputs']['monthly']['fixed']]
    annual=doc['outputs']['totals']['fixed']
    assert len(m)==12 and abs(sum(m)-annual['E_y'])<0.1
    cities.append(dict(name=name,lat=lat,lon=lon,e=[annual['E_y']]+m,sd=annual['SD_y']))
blob=json.dumps(dict(potential=potential,cities=cities,iso=json.loads(Path("iso.json").read_text()),data=data,year=latest,base=year,prices=prices),allow_nan=False,separators=(',',':'))
html=Path('template.html').read_text().replace('__DATA__',blob).replace('__MAP__',base64.b64encode(Path('atlas.png').read_bytes()).decode())
Path('public').mkdir(exist_ok=True)
Path('public/index.html').write_text(html)
