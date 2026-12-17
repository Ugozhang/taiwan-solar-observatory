"""Offline check. python verify_pvout.py PVOUT_level1.tif ne_10m_admin_0_countries.geojson"""
import sys,json
from pathlib import Path
import rasterio
from rasterio.mask import mask
import numpy as np
pv=json.loads(Path(__file__).with_name('potential.json').read_text())
with rasterio.open(sys.argv[1]) as d:
    assert d.crs.to_epsg()==4326
    for f in json.loads(Path(sys.argv[2]).read_text())['features']:
        code=f['properties']['ADM0_A3']
        if code not in ('TWN','DEU','BEL','DNK','JPN','NLD'):
            continue
        v,t=mask(d,[f['geometry']],crop=True,filled=False)
        weights=np.cos(np.deg2rad(t.f+t.e*(np.arange(v.shape[1])+.5)))[:,None]
        value=np.ma.average(v.astype(float),weights=np.broadcast_to(weights,v.shape))*365
        print(code,v.count(),round(value,4),pv[code][0],round(100*(value/pv[code][0]-1),4),'%')
