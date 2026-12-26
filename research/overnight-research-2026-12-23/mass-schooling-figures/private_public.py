"""Measure the timing of changes in secondary enrolment by sector and public staffing."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from textbook_audit import estimate, extract

OUT=Path(__file__).resolve().parent
LEVELS={'secondary':('2T3','20082'),'lower':('2','20064'),'upper':('3','20070')}
ISO=dict(x.split(':') for x in ('AL:ALB AT:AUT BA:BIH BE:BEL BG:BGR CH:CHE CY:CYP CZ:CZE DE:DEU '
        'DK:DNK EE:EST EL:GRC ES:ESP FI:FIN FR:FRA HR:HRV HU:HUN IE:IRL IS:ISL IT:ITA '
        'LI:LIE LT:LTU LU:LUX LV:LVA ME:MNE MK:MKD MT:MLT NL:NLD NO:NOR PL:POL PT:PRT '
        'RO:ROU RS:SRB SE:SWE SI:SVN SK:SVK TR:TUR UK:GBR XK:XKX').split())


def euro(path):
    data=json.loads(path.read_text())
    keys=data['id']
    cats=[sorted(data['dimension'][k]['category']['index'],key=data['dimension'][k]['category']['index'].get) for k in keys]
    rows=[]
    for idx,value in data['value'].items():
        dims=np.unravel_index(int(idx),data['size'])
        r={key:cat[i] for key,cat,i in zip(keys,cats,dims)}
        rows.append(dict(**r,value=value,flag=data.get('status',{}).get(idx,'')))
    return pd.DataFrame(rows)


def prepare(raw,mirror):
    folder=raw/'public-private'
    op=raw/'astra-inputs/OPRI-202602.zip'
    sd=raw/'comparative-transitions-dec26/sdg202611.zip'
    keys=['SAP.1.GLAST']+[key for lev,roll in LEVELS.values() for key in
          [roll,'SAP.'+lev,'ETOIP.'+lev+'.PR','ETOIP.'+lev+'.PU']]
    p=extract(op,'OPRI_DATA_NATIONAL.csv',keys)
    primary=extract(sd,'SDG_DATA_NATIONAL.csv',['AIR.1.GLAST'])['AIR.1.GLAST']*p['SAP.1.GLAST']/100
    regions={k:v['region'].strip() for k,v in json.loads((mirror/'meta.json').read_text()).items()
             if v['region'].strip()!='Aggregates'}
    frames=[]
    for name,(lev,roll) in LEVELS.items():
        cols={'roll':p[roll],'priv_share':p['ETOIP.'+lev+'.PR'],'pub_share':p['ETOIP.'+lev+'.PU'],
              'age':p['SAP.'+lev],'feeder':primary}
        d=pd.concat([x.stack().rename(k) for k,x in cols.items()],axis=1).rename_axis(['code','year']).reset_index()
        good=d.priv_share.between(0,100)&d.pub_share.between(0,100)&((d.pub_share+d.priv_share-100).abs()<0.1)&d['roll'].gt(0)
        for sector,share in [('private','priv_share'),('public','pub_share')]:
            d[sector]=(d['roll']*d[share]/100).where(good)
        d['teachers']=np.nan
        if name!='secondary':
            e=euro(folder/f'teach{lev}.json').query('sector=="PUB" and worktime=="TOTAL"').copy()
            e=e[~e.flag.str.contains('b|u|z|c',regex=True)].copy()
            e['code']=e.geo.map(ISO);e['year']=e.time.astype(int)
            staff=e.dropna(subset=['code']).set_index(['code','year']).value
            d['teachers']=staff.reindex(pd.MultiIndex.from_frame(d[['code','year']])).to_numpy()
        d['region']=d.code.map(regions)
        frames.append(d[d.region.notna()&d.year.between(1970,2024)].assign(level=name))
    pd.concat(frames).to_csv(OUT/'sector_panel.csv.gz',index=False,float_format='%.11g',compression={'method':'gzip','mtime':0})
    files=[op,sd,folder/'teach2.json',folder/'teach3.json',mirror/'meta.json']
    (OUT/'sector_inputs.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2)+'\n')


def analyze():
    data=pd.read_csv(OUT/'sector_panel.csv.gz')
    results=[];members=[]
    for level,panel in data.groupby('level'):
        dates=panel.set_index(['code','year'])
        pairs=[('private','public')]
        if level!='secondary': pairs.extend([('private','teachers'),('public','teachers')])
        if level=='lower': pairs.extend([('feeder','public'),('feeder','private')])
        for v,w in pairs:
            for spec in ['main','three_year','five_year','gap','own_trend','including_zero']:
                h=(3 if 'teachers' in (v,w) else 5) if spec not in ('three_year','five_year') else (3 if spec=='three_year' else 5)
                gap=int(spec=='gap')
                pieces=[]
                for i,offset in enumerate([0,h,h+gap,2*h+gap]):
                    p=dates[[v,w,'age']].copy().reset_index()
                    p['year']-=offset
                    pieces.append(p.set_index(['code','year']).add_suffix(str(i)))
                g=pd.concat(pieces,axis=1,join='inner').dropna().copy()
                variables=[]
                for col in ['age',v,w]:
                    for i in range(4):
                        key=col+str(i)
                        if spec=='including_zero' and col in ['private','public']:
                            # Pupils per 100 baseline-age residents. Both changes use the same base.
                            variables.append(key)
                        else: g=g[g[key]>0]
                for col in [v,w]:
                    for i in range(4):
                        key=col+str(i)
                        g[key]=100*g[key]/g.age0 if key in variables else np.log(g[key])
                g['agegain']=np.log(g.age1/g.age0)
                g=g.reset_index()
                g=g[g.groupby('code').code.transform('size')>=2].copy()
                for a,b in [(v,w),(w,v)]:
                    e=g.assign(x=g[a+'1']-g[a+'0'],y=g[b+'3']-g[b+'2'],prior=g[b+'1']-g[b+'0'])
                    c=[a+'0',b+'0','agegain']
                    if spec=='own_trend': c+=['prior']
                    tags=dict(level=level,first=a,next=b,spec=spec,span=h,gap=gap)
                    n=e.code.nunique()
                    row=dict(**tags,systems=n,windows=len(e))
                    if n>=10 and len(e)>=30:
                        f=e[['code','year','x','y',*c]]
                        r=estimate(f,c,True)
                        row.update(r=r['estimate'],lo=r['correlation_low'],hi=r['correlation_high'],p=r['p_slope_zero'])
                        u=estimate(f,c,False)
                        row.update(slope=u['estimate'],slope_low=u['low'],slope_high=u['high'])
                        if spec=='main':
                            acc=estimate(f.assign(y=(e[b+'3']-e[b+'2'])-(e[b+'1']-e[b+'0'])),c,False)
                            row['accel_slope']=acc['estimate'];row['accel_low']=acc['low'];row['accel_high']=acc['high']
                    if spec=='main':
                        for code,z in e.groupby('code'):
                            members.append(dict(**tags,code=code,anchors=' '.join(str(k) for k in z.year.sort_values())))
                    results.append(row)
    r=pd.DataFrame(results)
    for mask in [r.spec.eq('main')&r.level.eq('secondary'),
                 r.spec.eq('main')&r['first'].isin(['private','teachers'])&r.next.isin(['private','teachers']),
                 r.spec.eq('main')&r['first'].eq('feeder')]:
        p=r.loc[mask,'p'].fillna(1).sort_values()
        r.loc[p.index,'holm_family']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
    r.to_csv(OUT/'sector_results.csv',index=False,float_format='%.9g')
    pd.DataFrame(members).to_csv(OUT/'sector_coverage.csv',index=False)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    p.add_argument('--mirror',type=Path,default=Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data')
    p.add_argument('--from-archive',action='store_true')
    args=p.parse_args()
    if not args.from_archive: prepare(args.raw,args.mirror)
    analyze()
