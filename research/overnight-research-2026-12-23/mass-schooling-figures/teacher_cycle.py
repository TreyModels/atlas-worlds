"""Check two observable steps in the proposed teacher supply loop."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from textbook_audit import estimate, extract

OUT=Path(__file__).resolve().parent


def prepare(raw):
    panel=pd.read_csv(OUT.parent/'cross-level-dec26/annual_panel.csv.gz',
        usecols=['code','year','lower_staff','lower_age','upper_completion'])
    comp=extract(raw/'comparative-transitions-dec26/sdg202611.zip','SDG_DATA_NATIONAL.csv',['CR.MOD.2'])
    lower=comp['CR.MOD.2'].rename_axis(index='code',columns='year').stack().rename('lower')
    panel=panel.set_index(['code','year']).join(lower).reset_index()
    panel['density']=np.log(panel.lower_staff.where(panel.lower_staff>0)/panel.lower_age.where(panel.lower_age>0))
    rows=[]
    for span in (3,5):
        points=panel[['code','year','upper_completion','density','lower']].rename(columns={'upper_completion':'upper0','density':'staff0','lower':'lower0'})
        for step, cols in [(1,{'upper_completion':'upper1','density':'staff1'}),
                           (2,{'density':'staff2','lower':'lower2'}),(3,{'lower':'lower3'})]:
            part=panel[['code','year',*cols]].rename(columns=cols).copy()
            part['year']-=step*span
            points=points.merge(part,on=['code','year'],validate='one_to_one')
        rows.append(points.dropna().assign(span=span))
    pd.concat(rows).to_csv(OUT/'teacher_cycle_windows.csv',index=False,float_format='%.12g')


def run():
    rows=[]
    windows=pd.read_csv(OUT/'teacher_cycle_windows.csv')
    for span,g in windows.groupby('span'):
        g=g[g.groupby('code').code.transform('size')>=2].copy()
        g['school']=g.upper1-g.upper0
        g['staff']=g.staff2-g.staff1
        for link,x,y in [('completion_to_staff','school',g.staff),('staff_to_completion','staff',g.lower3-g.lower2)]:
            c=['upper0','lower0','staff0']
            q=g.assign(x=g[x],y=y)
            fit=estimate(q[['code','year','x','y',*c]],c,True)
            rows.append(dict(span=span,link=link,**{k:fit[k] for k in ['systems','windows','estimate','correlation_low','correlation_high','p_slope_zero']}))
    pd.DataFrame(rows).to_csv(OUT/'teacher_cycle_estimates.csv',index=False,float_format='%.10g')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--from-archive',action='store_true')
    p.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    args=p.parse_args()
    if not args.from_archive: prepare(args.raw)
    run()
