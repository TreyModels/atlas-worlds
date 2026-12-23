import json,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from experiment import task

def main():
 jobs=[('shapley',20325,seed,mask) for seed in (93007,93008,93009) for mask in range(64)]
 t=time.time()
 with ProcessPoolExecutor(max_workers=4) as pool,Path('runs.jsonl').open('a') as f:
  for result in pool.map(task,jobs,chunksize=8):f.write(json.dumps(result)+'\n')
 print('completed',len(jobs),'additional coalition evaluations in',round(time.time()-t,1),'seconds')
if __name__=='__main__':main()
