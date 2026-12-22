"""Fixed administrative catchments and possible short overwater links."""
from pathlib import Path
import sys
from collections import deque
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import label
root=Path(__file__).resolve().parent
def build(region):
    g=np.load(root.parents[1]/f'{region}-cells.npz')
    row,col,start,area,adj,pop=(g[k] for k in ('row','col','start','area','adj','people'))
    # Partition each internally connected starting footprint. Fixed candidate seats
    # are well-settled cells at least seven lattice steps apart within that footprint.
    n=len(row);unit=np.full(n,-1);depth=np.zeros(n,int);seats=[]
    for i in np.argsort(-pop,kind='stable'):
        if unit[i]>=0:continue
        seat=len(seats); seats.append(i);unit[i]=seat
        queue=deque([i])
        while queue:
            k=queue.popleft()
            if depth[k]>=6:continue
            for j in adj[:,k]:
                if start[j]==start[i] and unit[j]<0:
                    unit[j]=seat;depth[j]=depth[k]+1;queue.append(j)
    # Short direct maritime contacts between coastal cells. Interior of each
    # grid-line segment must stay over open water linked to domain boundary.
    raster=np.zeros((max(row)+1,max(col)+1))
    raster[row,col]=area
    water=raster<100
    components,_=label(water)
    ocean_ids=np.unique(np.r_[components[0],components[-1],components[:,0],components[:,-1]])
    ocean=water&np.isin(components,ocean_ids[ocean_ids>0])
    coast=(area<990)
    shore=np.flatnonzero(coast)
    rc=np.c_[row,col]
    pairs=cKDTree(rc[shore]).query_pairs(24,output_type='ndarray')
    edges=[[] for _ in range(n)]
    for i,j in shore[pairs]:
        delta=rc[j]-rc[i]
        steps=np.max(abs(delta))
        if steps<2:continue
        r,c=np.rint(rc[i]+np.arange(1,steps)[:,None]/steps*delta).astype(int).T
        if ocean[r,c].all():
            edges[i].append(j);edges[j].append(i)
    nodes=np.array([i for i in range(n) if edges[i]])
    offsets=np.cumsum([0]+[len(edges[i]) for i in nodes])
    neighbors=np.concatenate([edges[i] for i in nodes])
    print(region,'units',len(seats),'median unit area',np.median(np.bincount(unit,weights=area)),'sea edges',len(neighbors)//2,'coastal nodes',len(nodes))
    np.savez(root/f'{region}-network.npz',unit=unit,seats=seats,nodes=nodes,offsets=offsets,neighbors=neighbors)
if __name__=='__main__':build(sys.argv[1])
