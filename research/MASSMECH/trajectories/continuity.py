"""Post-inspection official entry and duration checks. See CHECKS.md."""
from common import *
import sys,gzip,hashlib
from zipfile import ZipFile
def extract(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==(D/'data/UPSTREAM.sha256').read_text().split()[0]
    lookup={code:(stage,f) for stage,ids in zip(ST,[['299905','299932'],['999975','999976'],['999977','999978']]) for code,f in zip(ids,['entry','duration'])}
    with ZipFile(path) as z:
        y=pd.read_csv(z.open('OPRI_DATA_NATIONAL.csv'),dtype={'INDICATOR_ID':str},chunksize=200000)
        data=pd.concat([x[x.INDICATOR_ID.isin(lookup)] for x in y])
    data=data[data.YEAR.between(1998,2024)&data.COUNTRY_ID.isin(basepanel().code)]
    data['stage']=data.INDICATOR_ID.map(lambda k:lookup[k][0])
    data['field']=data.INDICATOR_ID.map(lambda k:lookup[k][1])
    df=data.pivot(index=['stage','COUNTRY_ID','YEAR'],columns='field',values='VALUE').rename_axis(['stage','code','year'])
    (D/'data/school_structure.csv.gz').write_bytes(gzip.compress(df.to_csv().encode(),mtime=0))
def run():
    school=pd.read_csv(D/'data/school_structure.csv.gz').set_index(['stage','code','year'])
    p=basepanel().set_index(['stage','code','year'])
    q=pd.read_csv(R/'adjacent_pairs.csv')
    adj=q.stage.map(dict(zip(ST,['lower','primary','lower','upper'])))
    for target,stage in [('target',q.stage),('adjacent',adj)]:
        equal=np.ones(len(q),bool);known=equal.copy();safe=equal.copy()
        for side in ['first','other']:
            ix=[pd.MultiIndex.from_arrays([stage,q[side],q.year+i]) for i in [-4,-1,0,3]]
            grades=np.stack([school.reindex(k)[['entry','duration']].values for k in ix])
            known &= (grades>0).all(axis=(0,2))
            equal &= (grades==grades[0]).all(axis=(0,2))
            v=np.stack([p.ratio.reindex(k).to_numpy() for k in ix])
            safe &= (v[:2]<=130).all(axis=0)&(abs(v[1]-v[0])<=20)
            if target=='target':safe &= (v[2:]<=130).all(axis=0)&(abs(v[3]-v[2])<=20)
        q[target+'_known']=known
        q[target+'_stable']=known&equal
        q[target+'_bounded']=safe
    q['both_stable']=q.target_stable&q.adjacent_stable
    q['bounded']=q.target_bounded&q.adjacent_bounded
    q['before2012']=(q.year+3)<2012
    q['after2014']=(q.year-4)>2014
    q['stable_bounded']=q.bounded&(q.both_stable|(q.stage.eq('tertiary')&q.adjacent_stable))
    cols=['target_known','target_stable','adjacent_known','adjacent_stable','both_stable','bounded','stable_bounded','before2012','after2014']
    write(q[['stage','year','first','other','prior','other_outcome','hit']+cols],'structure_pairs')
    out=[]
    for (s,c),g in q[q.hit.notna()].groupby(['stage','prior']):
        for name in cols:
            mask=g[name]
            if s=='tertiary' and name in ['target_known','target_stable','both_stable']:continue
            z=g[mask]
            out.append(dict(stage=s,prior=c,screen=name,available=len(g),excluded=(~mask).sum(),pairs=len(z),
                            favourable=z.hit.sum(),share=z.hit.mean(),earlier_roll_faster=(z.prior_number>0).sum()))
    write(pd.DataFrame(out),'structure_summary')
if __name__=='__main__':
    if len(sys.argv)>1:extract(Path(sys.argv[1]))
    run()
