"""Refresh the public inputs. No microdata. Analysis itself uses only the packaged CSVs."""
import hashlib,json,sys
from pathlib import Path
from zipfile import ZipFile
import pandas as pd
import numpy as np

HERE=Path(__file__).resolve().parent
STAGES=['primary','secondary','tertiary']
EXPECTED={'monthly':'e87064122590982c715ca574f63b97a4986a8c0a6bbc8bccc0361cdf1d2ac6dd',
          'hourly':'240e8b57735c0085d9f47d551360af661187eee1f9dfa4635ae86f80e0124ed8',
          'eurostat':'27077e85b8aac0558fcf1434766d6caeb7c1520e7a94500e462af464038a1f8d',
          'cp101':'fb97c9a342c478b45faabe9544e9b619a63bf36a9dc946ed76d245160df9d5d9',
          'sdg':'cb74bb6a8d81f4aed1a173732545954a1ddd09008dbd55a4a14a4036723b0fea',
          'roll':'dc9b46ab8442c6314915d16d361d6a7ea6881e715e5bb998a73653a4c323efc6'}
GEO=dict(x.split(':') for x in """AL:ALB AT:AUT BA:BIH BE:BEL BG:BGR CH:CHE CY:CYP CZ:CZE DE:DEU DK:DNK EE:EST EL:GRC
ES:ESP FI:FIN FR:FRA HR:HRV HU:HUN IE:IRL IS:ISL IT:ITA LT:LTU LU:LUX LV:LVA ME:MNE MK:MKD MT:MLT NL:NLD
NO:NOR PL:POL PT:PRT RO:ROU RS:SRB SE:SWE SI:SVN SK:SVK TR:TUR UK:GBR XK:XKX""".split())
def save(data,name):
    data.to_csv(HERE/(name+'.csv'),index=False,float_format='%.14g')
def wages(file,indicator):
    a=pd.read_csv(file,compression='gzip',keep_default_na=False)
    assert set(a.indicator)=={indicator}
    a=a[a.sex.eq('SEX_T')&a.obs_status.eq('')&a.time.le(2024)].copy()
    a["obs_value"]=pd.to_numeric(a.obs_value,errors="coerce")
    a=a[a.obs_value.gt(0)]
    a['note']=a.note_indicator+'|'+a.note_source+'|'+a.note_classif
    a=a.rename(columns={'ref_area':'code','time':'year'})
    assert not a.duplicated(['code','source','year','classif1']).any()
    return a
def derive(pay,kind):
    k=['code','source','year']
    specs=[(f'{kind}_{s}',s,'AGGREGATE_'+high,'AGGREGATE_'+low)
        for s,high,low in zip(STAGES,['BAS','INT','ADV'],['LTB','BAS','INT'])]
    if kind=='monthly':
        for v in ['11','97']:
            name='v'+v+'_';p='ISCED'+v+'_'
            specs.extend([(name+'primary_none','primary',p+'1',p+'X'),
               (name+'primary_less','primary',p+'1','AGGREGATE_LTB'),
               (name+'lower','secondary',p+'2',p+'1'),
               (name+'upper','secondary',p+'3',p+'2'),
               (name+'tertiary','tertiary',p+('6' if v=='11' else '5'),p+'3')])
    def part(label):
        return pay.loc[pay.classif1=='EDU_'+label,k+['obs_value','note']]
    frames=[]
    for name,stage,hi,lo in specs:
        f=part(hi).merge(part(lo),on=k,validate='1:1',suffixes=('_high','_low'))
        f['notes']=f.note_high+';'+f.note_low
        f['premium']=100*np.log(f.obs_value_high/f.obs_value_low)
        f['stage']=stage;f['definition']=name
        f['numerator']=hi;f['denominator']=lo
        frames.append(f[k+['stage','definition','numerator','denominator','notes','premium']])
    return pd.concat(frames,ignore_index=True)
def purchases(files):
    rows=[]
    for p in files:
        d=json.loads(p.read_bytes())['series']
        assert d['num_found']==len(d['docs'])
        for obs in d['docs']:
            geo=obs['dimensions']['geo'];cp=obs['dimensions']['coicop']
            if geo not in GEO or cp=='CP10':continue
            assert obs['dimensions']['unit']=='CLV15_MNAC' and obs['dimensions']['freq']=='A'
            stage={'CP101':'primary','CP102':'secondary','CP104':'tertiary'}[cp]
            flags=dict(obs['observations_attributes']).get('OBS_FLAG','')
            if isinstance(flags,str):flags=[flags]*len(obs['period'])
            assert len(flags)==len(obs['period']) and set(flags)<=set(['','e','p'])
            for y,v,flag in zip(obs['period'],obs['value'],flags):
                val=pd.to_numeric(v,errors='coerce')
                if val>0 and int(y)<=2024:rows.append((GEO[geo],int(y),stage,val*1e6,flag))
    return pd.DataFrame(rows,columns=['code','year','stage','real_total','flag'])
def students(path):
    inc={f'XUNIT.PPPCONST.{c}.FSHH.FFNTR':s for c,s in zip(['1','2T3','5T8'],STAGES)}
    with ZipFile(path) as z:
        it=pd.read_csv(z.open('SDG_DATA_NATIONAL.csv'),chunksize=200000,keep_default_na=False,dtype={'INDICATOR_ID':str,'VALUE':str})
        x=pd.concat([a for v in it if len(a:=v[v.INDICATOR_ID.isin(inc)])])
    x['VALUE']=pd.to_numeric(x.VALUE,errors='coerce')
    x=x[(x.MAGNITUDE=='')&x.VALUE.gt(0)&x.YEAR.le(2024)].copy()
    x['stage']=x.INDICATOR_ID.map(inc)
    x=x.rename(columns=dict(COUNTRY_ID='code',YEAR='year',VALUE='per_student',QUALIFIER='flag'))
    return x[['code','year','stage','per_student','flag']]
def enrolment(path):
    a=pd.read_csv(path,dtype={'stage':str},low_memory=False).dropna(subset=['private'])
    a['level']=a.stage.map({'1':'primary','2':'secondary','3':'secondary','5T8':'tertiary'})
    assert not a.duplicated(['code','year','stage']).any()
    b=a.groupby(['code','year','level']).private.agg(['sum','size']).reset_index()
    return b[(b['size']==np.where(b.level=='secondary',2,1))&(b['sum']>0)].rename(
        columns={'sum':'count','level':'stage'})[['code','year','stage','count']]
def run(paths):
    for k,v in paths.items():assert hashlib.sha256(v.read_bytes()).hexdigest()==EXPECTED[k],v
    pay=pd.concat([derive(wages(paths[k],ind),k) for k,ind in
         [('monthly','EAR_EMTA_SEX_EDU_NB'),('hourly','EAR_EHRA_SEX_EDU_NB')]])
    save(pay,'premiums')
    keys=['code','year','stage']
    pop=pd.read_csv(HERE/'government/spending.csv')[keys+['population','age']]
    hh=purchases([paths['eurostat'],paths['cp101']]).merge(pop,on=keys,how='left',validate='1:1')
    for key,d in [('household',hh),('student',students(paths['sdg'])),('private',enrolment(paths['roll']))]:
        assert not d.duplicated(keys).any()
        save(d.sort_values(keys),key)
    (HERE/'sources.sha256').write_text(''.join(EXPECTED[k]+'  '+v.name+'\n' for k,v in paths.items()))
    print('Verified inputs and wrote',len(pay),'premium rows.')
if __name__=='__main__':
    raw=Path(sys.argv[1]).expanduser()
    base=Path(sys.argv[2]).expanduser()
    run(dict(monthly=raw/'surplus-actors-dec26/ilo.bin',hourly=raw/'massmech-ilo/EAR_EHRA_SEX_EDU_NB_A.csv.gz',
      eurostat=raw/'surplus-actors-dec26/eurostat.json',cp101=Path(sys.argv[3]),
      sdg=raw/'comparative-transitions-dec26/sdg202611.zip',roll=base/'motor-test/aggregate.csv.gz'))
