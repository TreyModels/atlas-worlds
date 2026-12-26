"""Test youth headcount growth against later school growth, coverage and compulsory schooling."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
from textbook_audit import extract

OUT=Path(__file__).resolve().parent
STAGES={'primary':('1','20062','20162','299932'),'lower':('2','20064','20164','999976'),
        'upper':('3','20070','20170','999978'),'tertiary':('5T8','25053','25003',None)}


def build(raw,mirror):
    op=raw/'astra-inputs/OPRI-202602.zip'; sd=raw/'comparative-transitions-dec26/sdg202611.zip'
    raw_age=raw/'youth-response/ages.csv'; region_path=mirror/'meta.json'
    ages=pd.read_csv(raw_age).rename(columns={'Code':'code','Year':'year','Ages 5-14':'children','Ages 15-24':'youth'})
    ages['population']=ages[['children','youth','Under-5s','Ages 25-64','Ages 65+']].sum(axis=1,min_count=5)
    ages.query('code=="OWID_WRL"')[['year','children','youth','population']].to_csv(OUT/'youth_world.csv',index=False)
    regions={k:v['region'].strip() for k,v in json.loads(region_path.read_text()).items() if v['region'].strip()!='Aggregates'}
    opkeys=['400','401']; sdkeys=['GER.5T8']
    for level,(k,n,teachers,duration) in STAGES.items():
        opkeys += [n,teachers,'SAP.'+k]
        if duration:
            opkeys += [duration,'OFST.'+k+'.CP','ETOIP.'+k+'.PU','ETOIP.'+k+'.PR']
            sdkeys += ['CR.MOD.'+k,'ROFST.'+k+'.CP']
    data=extract(op,'OPRI_DATA_NATIONAL.csv',opkeys)
    outcomes=extract(sd,'SDG_DATA_NATIONAL.csv',sdkeys)
    hist=pd.read_csv(OUT.parent/'global-history-dec26/historical_cells.csv')
    history=hist.pivot(index=['code','year'],columns='stage',values='enrolment')
    frames=[]
    for level,(k,roll,staff,duration) in STAGES.items():
        series=dict(roll=data[roll],staff=data[staff],age=data['SAP.'+k])
        if duration:
            pub=data['ETOIP.'+k+'.PU']
            private=data['ETOIP.'+k+'.PR']
            valid=pub.ge(0)&pub.le(100)&private.ge(0)&private.le(100)&(pub+private-100).abs().lt(.1)
            series.update(duration=data[duration],outside=data['OFST.'+k+'.CP'],completion=outcomes['CR.MOD.'+k],
                          outside_rate=outcomes['ROFST.'+k+'.CP'],public=data[roll]*pub.where(valid)/100)
        else:
            series['participation']=outcomes['GER.5T8']
        series['exit_age']=data['400'].where(data['400']>0)+data['401'].where(data['401']>0)
        school=pd.concat([v.stack().rename(name) for name,v in series.items()],axis=1).rename_axis(['code','year'])
        f=ages[ages.code.isin(regions)][['code','year','children','youth','population']].set_index(['code','year']).join(school)
        f['region']=f.index.get_level_values('code').map(regions)
        if level in ['primary','upper','tertiary']:
            f['historical']=history[{'primary':'pri','upper':'sec','tertiary':'ter'}[level]]
        frames.append(f.reset_index().assign(level=level))
    pd.concat(frames).to_csv(OUT/'youth_panel.csv.gz',index=False,float_format='%.12g',compression={'method':'gzip','mtime':0})
    files=[op,sd,raw_age,region_path,OUT.parent/'global-history-dec26/historical_cells.csv']
    (OUT/'youth_hashes.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2)+'\n')


def regress(d,controls):
    d=d.replace([np.inf,-np.inf],np.nan).dropna(subset=['x','y',*controls])
    d=d[d.groupby('code').code.transform('size')>=2].copy()
    n,g=len(d),d.code.nunique()
    if g<10 or n<=g+12 or d.x.std()==0 or d.y.std()==0: return dict(countries=g,windows=n)
    flags=pd.get_dummies(d[['code','year']].astype(str),drop_first=True,dtype=float)
    z=np.column_stack([np.ones(n),d[controls],flags]);xy=d[['x','y']].to_numpy()
    b,_,rank,_=np.linalg.lstsq(z,xy,rcond=None)
    x,y=(xy-z@b).T
    beta=x@y/(x@x)
    scores=pd.Series(x*(y-beta*x)/(x@x)).groupby(d.code.to_numpy()).sum()
    se=np.linalg.norm(scores)*np.sqrt(g/(g-1)*(n-1)/(n-rank-1))
    half=t.ppf(.975,g-1)*se
    return dict(countries=g,windows=n,slope=beta,low=beta-half,high=beta+half,
                p=2*t.sf(abs(beta/se),g-1),first=d.year.min(),last=d.year.max())


def log(x):
    return np.log(x.where(x>0))


def run():
    panel=pd.read_csv(OUT/'youth_panel.csv.gz')
    results=[];ledger=[];descriptive=[];events=[]
    for level,g in panel.groupby('level'):
        working=g.copy()
        working['fixed']=working.children if level in ('primary','lower') else working.youth
        for gap in [0,1]:
            # The outside-school test and independent age tests use the same timing.
            parts=[]
            for j,offset in enumerate([-5,0,gap,5+gap]):
                z=working.drop(columns=['level','region']).copy()
                z.year-=offset
                parts.append(z.set_index(['code','year']).add_suffix(str(j)))
            a=pd.concat(parts,axis=1,join='inner').reset_index()
            grid=a.year.mod(5).eq(0)
            for metric in ['roll','staff','public','outside','outside_rate','completion','participation','historical','exit_age']:
                if metric=='historical' and (gap or level=='lower'): continue
                if metric=='exit_age' and level!='upper': continue
                d=a.loc[grid].copy()
                if metric in ('roll','staff','public'):
                    d['y']=100*(log(d[metric+'3'])-log(d[metric+'2']))
                    d['y0']=log(d[metric+'0'])
                elif metric=='outside':
                    d['y']=100*(d.outside3-d.outside2)/d.age2
                    d['y0']=100*d.outside0/d.age0
                else:
                    d['y']=d[metric+'3']-d[metric+'2'];d['y0']=d[metric+'0']
                for spec in ['stage_age','stable_duration','fixed_age','relative_growth','prior','outside_pressure']:
                    if metric=='historical' and spec not in ('fixed_age','relative_growth'): continue
                    if metric=='exit_age' and spec not in ('fixed_age','relative_growth','outside_pressure'): continue
                    if spec=='stable_duration' and level=='tertiary': continue
                    if spec=='outside_pressure' and (level=='tertiary' or metric in ('outside','outside_rate')): continue
                    z=d.copy(); controls=['y0','pop0']
                    if spec=='outside_pressure':
                        z['x']=100*(z.outside1-z.outside0)/z.age0/10
                        z['pop0']=log(z.age0)
                        z['past_age']=log(z.age1)-log(z.age0);controls+=['past_age']
                    else:
                        who='fixed' if spec in ('fixed_age','relative_growth') else 'age'
                        z['pop0']=log(z[who+'0'])
                        z['x']=(log(z[who+'1'])-z.pop0)/np.log(1.1)
                        if spec=='relative_growth':
                            z['total_growth']=log(z.population1)-log(z.population0)
                            controls+=['total_growth']
                        if spec=='stable_duration':
                            z=z[z[[f'duration{i}' for i in range(4)]].notna().all(axis=1)&z[[f'duration{i}' for i in range(4)]].nunique(axis=1).eq(1)]
                        if spec=='prior':
                            if metric in ('roll','staff','public'):
                                z['prev']=100*(log(z[metric+'1'])-z.y0)
                            elif metric=='outside': z['prev']=100*(z.outside1-z.outside0)/z.age0
                            else: z['prev']=z[metric+'1']-z.y0
                            controls+=['prev']
                    r=regress(z,controls)
                    if not r['countries']: continue
                    results.append(dict(level=level,metric=metric,spec=spec,gap=gap,**r))
                    if spec in ('stage_age','fixed_age','outside_pressure') and gap==0:
                        z=z.dropna(subset=['x','y',*controls]);z=z[z.groupby('code').code.transform('size')>=2]
                        ledger.append(z[['code','year','x','y',*controls]].assign(level=level,metric=metric,spec=spec))
                    if metric=='exit_age' and spec=='fixed_age' and gap==0:
                        z=z.dropna(subset=['x','y',*controls])
                        for tag,v in [('youth grew',z[z.x>0]),('flat or declined',z[z.x<=0])]:
                            events.append(dict(group=tag,windows=len(v),systems=v.code.nunique(),raised=int(v.y.ge(1).sum())))
        if level=='tertiary': continue
        # One common calendar interval per system. Separate counts from rates.
        counts=working[working.year.isin([2000,2019])].set_index(['code','year'])
        base=counts.xs(2000,level='year');last=counts.xs(2019,level='year')
        names=['age','roll','outside','outside_rate','completion','duration']
        d=base[names].add_suffix('0').join(last[names].add_suffix('1')).dropna()
        d=d[d.duration0.eq(d.duration1)]
        for tag,z in [('all',d),('growing',d[d.age1>d.age0]),('shrinking',d[d.age1<=d.age0])]:
            descriptive.append(dict(level=level,sample=tag,countries=len(z),more_pupils=(z.roll1>z.roll0).sum(),
                fewer_outside=(z.outside1<z.outside0).sum(),lower_outside_rate=(z.outside_rate1<z.outside_rate0).sum(),
                higher_completion=(z.completion1>z.completion0).sum(),
                age_change_thousands=(z.age1-z.age0).sum()/1000,pupil_change_thousands=(z.roll1-z.roll0).sum()/1000))
    r=pd.DataFrame(results)
    # Main family: prior age growth against next roll, staff or official completion at each applicable level.
    mask=r.spec.eq('stage_age')&r.gap.eq(0)&r.metric.isin(['roll','staff','completion','participation'])
    p=r.loc[mask,'p'].fillna(1).sort_values()
    r.loc[p.index,'holm_main']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
    r.to_csv(OUT/'youth_results.csv',index=False,float_format='%.9g')
    pd.concat(ledger).to_csv(OUT/'youth_windows.csv.gz',index=False,float_format='%.10g',compression={'method':'gzip','mtime':0})
    pd.DataFrame(descriptive).to_csv(OUT/'youth_2000_2019.csv',index=False,float_format='%.9g')
    pd.DataFrame(events).to_csv(OUT/'youth_exit_events.csv',index=False)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--from-archive',action='store_true')
    p.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    p.add_argument('--mirror',type=Path,default=Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data')
    args=p.parse_args()
    if not args.from_archive: build(args.raw,args.mirror)
    run()
