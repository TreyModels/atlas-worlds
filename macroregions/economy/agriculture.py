"""Dimensionless 1970–2000 climate/terrain proxy from WorldClim 2.1, 10 arcminute.
Source: https://www.worldclim.org/data/worldclim21.html (BIO1, BIO12, elevation).
Uses the frontier-atlas temperature, precipitation, altitude and relief transforms.
Grid windows are centered on the supplied land points. Coastline differences may
leave a window empty; use the nearest valid land pixel in equal-area coordinates.
No soil, irrigation, period-specific crops or historical yields enter the index.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from pyproj import Transformer


def potential(lon, lat, source=None):
    root = Path(source) if source else Path(__file__).with_name('worldclim')
    def read(name):
        with Image.open(root / f'wc2.1_10m_{name}.tif') as image:
            return np.asarray(image).astype(float)
    t, rain, z = (read(name) for name in ('bio_1','bio_12','elev'))
    valid = (t > -100) & (rain >= 0) & (z > -500)
    project = Transformer.from_crs(4326,6933,always_xy=True)
    x,y = project.transform(np.asarray(lon),np.asarray(lat))
    half = np.sqrt(1000)*500
    xx,_ = project.transform(-180+(np.arange(2160)+.5)/6,np.zeros(2160))
    _,yy = project.transform(np.zeros(1080),90-(np.arange(1080)+.5)/6)
    cols = np.flatnonzero((xx >= x.min()-300000)&(xx <= x.max()+300000))
    rows = np.flatnonzero((yy >= y.min()-300000)&(yy <= y.max()+300000))
    ri,ci = np.where(valid[np.ix_(rows,cols)])
    ri,ci = rows[ri],cols[ci]
    tree = cKDTree(np.column_stack((xx[ci],yy[ri])))
    coords=np.column_stack((x,y))
    groups=tree.query_ball_point(coords,half,p=np.inf)
    output=np.zeros(len(x))
    for i,group in enumerate(groups):
        idx=group if len(group) else [tree.query(coords[i])[1]]
        rr,cc=ri[idx],ci[idx]
        elevation=z[rr,cc]
        farm=np.clip((t[rr,cc]+1)/11,.08,1)*np.clip((rain[rr,cc]-210)/480,.08,1)
        farm*=np.exp(-np.maximum(elevation-300,0)/1800)
        relief=np.ptp(np.quantile(elevation,[.1,.9]))
        output[i]=farm.mean()*np.exp(-relief/3600)
    assert np.all((output>0)&(output<=1))
    return output
