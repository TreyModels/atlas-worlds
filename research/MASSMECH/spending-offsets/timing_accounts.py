"""Post hoc OECD timing comparison and aligned-date sensitivity."""
import pandas as pd
from offsets import ROOT,STAGES,contrast,save,windows
k=['code','stage','start','end']
c=k+['government','household']
d=windows(pd.read_csv(ROOT/'matched.csv'),3)[c]
a=pd.read_csv(ROOT/'accounts/oecd_panel.csv').query("pair == True").rename(
    columns={'ggrowth':'government','hgrowth':'household'})[c]
def rates(frame):
    p=frame.merge(frame.assign(start=frame.start-4),on=k[:-1],suffixes=('','_late'),validate='1:1')
    assert p.end_late.eq(p.end+4).all()
    return pd.DataFrame(contrast(frame,'simultaneous')+contrast(p,'forward')+contrast(p,'reverse'))
allrows=[]
for source,df,other in [('OECD',a,d),('Eurostat_UIS',d,a)]:
    allrows+=[rates(df).assign(source=source,sample='all'),
              rates(df.merge(other[k],on=k,validate='1:1')).assign(source=source,sample='same_windows')]
z=pd.concat(allrows,ignore_index=True)
m=z[(z['sample']=='same_windows')&z.diff_pp.notna()].copy()
common=m.groupby(['code','stage','timing']).source.transform('size')==2
z=pd.concat([z,m[common].assign(sample='same_windows_and_countries')],ignore_index=True)
save(z,'accounts_timing_by_country')
out=[]
for (sample,source,stage,timing),q in z.groupby(['sample','source','stage','timing']):
    ok=q.diff_pp.notna()
    out.append(dict(sample=sample,source=source,stage=stage,timing=timing,
               eligible=len(q),n=ok.sum(),windows=q.loc[ok,'windows'].sum(),
               positive=(q.diff_pp>0).sum(),negative=(q.diff_pp<0).sum(),mean_pp=q.diff_pp.mean()))
save(pd.DataFrame(out),'accounts_timing')
