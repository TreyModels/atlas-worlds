"""Decode a single edge/draw's stored group outcomes without expanding the full archive."""
import json,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
if len(sys.argv)!=5:raise SystemExit('usage: decode_outcomes.py DRAW X Y TREND_0_OR_1')
draw=int(sys.argv[1]);spec=[sys.argv[2],sys.argv[3],int(sys.argv[4])];meta=json.load(open(P/'metadata_outcomes_0.json'));j=meta['specs'].index(spec);z=np.load(P/'draws_outcomes'/f'{draw:03}.npz');offset=0
for grouping in meta['groups']:
 for item in grouping['groups']:
  v=int(z['cell_bits'][offset,j]);offset+=1
  print(json.dumps({'grouping':grouping['name'],'family':grouping['family'],'label':item['label'],'tag':item['tag'],'size':item['size'],'variants':[{'eligible':bool(v&(1<<k)),'same_significant':bool(v&(1<<(5+k)))} for k in range(5)],'legacy_positive':bool(v&(1<<10)),'legacy_negative':bool(v&(1<<11)),'joint_CR0_positive':bool(v&(1<<12)),'joint_CR0_negative':bool(v&(1<<13)),'joint_CR1_positive':bool(v&(1<<14)),'joint_CR1_negative':bool(v&(1<<15))}))
