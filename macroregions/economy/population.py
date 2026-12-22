"""Initial inhabitants/km² from HYDE 3.2 baseline. No later dates enter the model."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

def initial_density(lon, lat):
    """Sample at representative land points; nearest valid raster cell for coastal mismatches."""
    estimates = []
    for date in ('1000BC', '0AD'):
        with Image.open(Path(__file__).with_name(f'popd_{date}.tif')) as raster:
            west,north = raster.tag_v2[33922][3:5]
            dx,dy = raster.tag_v2[33550][:2]
            data = np.asarray(raster)
        col=np.floor((np.asarray(lon)-west)/dx).astype(int)
        row=np.floor((north-np.asarray(lat))/dy).astype(int)
        sampled=data[row,col].copy()
        missing=sampled<0
        if missing.any():
            # Coordinates outside the source land mask inherit nearest valid density
            # in raster-index space within this region. Preserve genuine zero density.
            r0=max(0,row.min()-24);c0=max(0,col.min()-24)
            valid=np.argwhere(data[r0:row.max()+25,c0:col.max()+25]>=0)+[r0,c0]
            _,indexes=cKDTree(valid).query(np.c_[row[missing],col[missing]])
            sampled[missing]=data[tuple(valid[indexes].T)]
        estimates.append(sampled)
    return .30*estimates[0]+.70*estimates[1]
