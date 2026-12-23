"""Original SHP vertex order; unchanged historical spdep C kernel preparation."""
from pathlib import Path
import io, zipfile, struct, urllib.request, tarfile, hashlib, json, csv
import numpy as np
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'inputs'; RUN=ROOT/'runtime-library'; MAP=ROOT/'source/archive/R/map'
OUT.mkdir(exist_ok=True); RUN.mkdir(exist_ok=True)
url='https://cran.r-project.org/src/contrib/Archive/spdep/spdep_1.1-3.tar.gz'
blob=urllib.request.urlopen(url).read()
(RUN/'spdep_1.1-3.tar.gz').write_bytes(blob)
tar=tarfile.open(fileobj=io.BytesIO(blob))
for name in ['src/polypoly.c','src/spdep.h','R/poly2nb.R','DESCRIPTION']:
    (RUN/Path(name).name).write_bytes(tar.extractfile('spdep/'+name).read())
archive=zipfile.ZipFile(MAP/'World5_Nodta.zip')
data=archive.read(next(n for n in archive.namelist() if n.endswith('.shp')))
position=100; polygons=[]
while position<len(data):
    number,length=struct.unpack_from('>ii',data,position);position+=8
    record=data[position:position+2*length];position+=2*length
    assert struct.unpack_from('<i',record)[0]==5
    parts,npoints=struct.unpack_from('<ii',record,36)
    offsets=list(struct.unpack_from('<'+'i'*parts,record,44))+[npoints]
    xy=np.asarray(struct.unpack_from('<'+'d'*(2*npoints),record,44+4*parts)).reshape(-1,2)
    # Historical SpatialPolygons path removes the first closing vertex per ring.
    points=np.concatenate([xy[offsets[j]+1:offsets[j+1]] for j in range(parts)])
    assert number==len(polygons)+1
    polygons.append(points)
with (OUT/'vertices.csv').open('w',newline='') as handle:
    writer=csv.writer(handle,lineterminator='\n');writer.writerow(['polygon','x','y'])
    for i,points in enumerate(polygons,1):
        writer.writerows((i,float(x),float(y)) for x,y in points)
points=np.concatenate(polygons)
owners=np.repeat(np.arange(len(polygons)),[len(p) for p in polygons])
snap=float(np.sqrt(np.finfo(float).eps))
pairs=cKDTree(points).query_pairs(snap,output_type='ndarray')
a,b=owners[pairs[:,0]],owners[pairs[:,1]]; keep=a!=b
a,b=np.minimum(a[keep],b[keep]),np.maximum(a[keep],b[keep])
unique,counts=np.unique(a*len(polygons)+b,return_counts=True)
edges=unique[counts>=2]; neighbors=[[] for _ in polygons]
for key in edges:
    i,j=divmod(int(key),len(polygons));neighbors[i].append(j+1);neighbors[j].append(i+1)
(OUT/'python-rook.txt').write_text(''.join(' '.join(map(str,sorted(n)))+'\n' for n in neighbors))
(OUT/'preparation.json').write_text(json.dumps(dict(polygons=len(polygons),vertices=len(points),snap=snap,
    python_rook_edges=len(edges),historical_spdep_version='1.1-3',historical_spdep_tar_sha256=hashlib.sha256(blob).hexdigest(),
    spdep_source=url,author_package_version='not specified in archive',
    method='Unchanged historical spdep C kernel plus independent Python shared-vertex validation; no reprojection or repair'),indent=2)+'\n')
for stem in ['World5','World5_Nodta']:
    z=zipfile.ZipFile(MAP/(stem+'.zip'))
    (OUT/(stem+'.dbf')).write_bytes(z.read(next(n for n in z.namelist() if n.endswith('.dbf'))))
print('Prepared',len(polygons),'polygons;',len(edges),'independent rook edges')
