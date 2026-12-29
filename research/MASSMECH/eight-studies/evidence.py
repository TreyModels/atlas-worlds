"""Write selected aggregate evidence registers. Run after build.py --rerun."""
import sys,json,os
import pandas as pd, numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
def evidence(i):
    d=root/i
    records={}
    def record(key,**items):
        records[key]={k:float(v) for k,v in items.items() if pd.notna(v) and isinstance(v,(int,float,np.number))}
    def read(name):return pd.read_csv(d/name)
    if i=='01':
        a=read('inputs/changes.csv')
        b=read('inputs/bootstrap.csv')
        p=read('inputs/predictions.csv')
        for name,g in a.groupby('stage'):
            both=g.dropna(subset=['d'])
            q=b[(b.stage_or_pair==name)&(b.metric=='factor')].iloc[0]
            record(name,total=len(g),finite=len(both),narrow=sum(g.absolute_pp<0),declines=sum(both.d<0),mixed=sum((both.d<0)&(both.absolute_pp>0)),median=np.exp(both.d.median()),lo=q.lo,hi=q.hi,draws=q.replicates)
        for model in ['majority','fixed','logit']:
            q=p[p.model==model]
            record(model,**q.groupby('stage').hit.sum().to_dict(),hits=q.hit.sum(),cases=len(q))
        record('timing',**read('inputs/timing.csv').query('route=="conditional" and contrast=="difference"').iloc[0].to_dict())
    if i=='02':
        a=read('balanced_accounts.csv').query('measure=="oecd" and sample=="panel"')
        for name,g in a.groupby('stage'):
            c=g[g.dg<0]; b=g[g.dg>=0]
            ok=(c.dh+c.dg>=0).groupby(c.code).mean()
            loo=100*(ok.sum()-ok)/(len(ok)-1)
            record(name,countries=len(ok),intervals=len(g),cuts=len(c),increases=sum(c.dh>0),full=sum(c.dg+c.dh>=0),net=sum(c.dtotal>0),nocut=len(b),othernet=sum(b.dtotal>0),mean=ok.mean()*100,lo=loo.min(),hi=loo.max())
        for row in read('comparison.csv').query('rule=="disjoint" or rule=="5%"').to_dict('records'):
            record(row['stage']+'_'+row['rule'],**row)
    if i=='03':
        for q in read('demography.csv').query("model=='both'").to_dict('records'):
            record(str(q['years'])+q['sample'],**q,origins=len(read('matched-1.csv')) if q['sample']=='matched' else read('estimates.csv').set_index('spec').loc['count forward '+str(q['years'])+' all','origins'])
        for q in read('estimates.csv').to_dict('records'):
            if q['spec'].startswith('count forward'):
                record(q['spec'],**q,change_abs=q['added_abs']-q['base_abs'])
    if i=='04':
        a=read('data/enrolment.csv').query("stage=='primary' and f1<f0")
        record('national',start=a.start.min(),end=a.end.max(),n=len(a),more=(a.p1>a.p0).sum(),less=(a.p1<a.p0).sum(),smaller_share=((a.p1>a.p0)&(a.p1*a['pop0']<a.p0*a['pop1'])).sum())
        import re
        for line in (d/'replay.log').read_text().splitlines():
            v=line.split()
            if len(v)==8 and v[1] in ('births','growth','share','enrolled','staff','density','finish') and v[0].isdigit():
                record(v[1],**dict(zip(('pairs','increase','decrease','difference','low','high'),map(float,v[2:]))))
        assert 'finish' in records
    if i=='05':
        comp=read('splits.csv')
        record('screen',tests=len(comp),selected=sum(comp.holm_diff<.05))
        for r in comp[(comp.moderator=='income')&comp.series.str.contains('tax')].to_dict('records'):
            record(r['series'],**r)
        for q in read('results.csv').to_dict('records'):record(q['model'],**q)
    if i=='06':
        for row in read('replication.csv').to_dict('records'):record(row['scenario']+' '+row['model'],**row)
        for row in read('performance.csv').to_dict('records'):
            record(row['shape']+' '+str(row['dose'])+' '+row['method'],**row)
        for line in (d/'replay.log').read_text().splitlines():
            if line.startswith("trends ") and "exact pooled %" in line:
                fields=line.split()
                vals=map(float,line.split('[')[1].split(']')[0].split())
                record('projection '+fields[1],systems=int(fields[3]),rows=int(fields[5]),**dict(zip(('zero','two','five','ten','delayed','region','income'),vals)))
        s=read('split.csv')
        record('partition',training=s.training.sum(),test=sum(~s.training),countries=len(s))
    if i=='07':
        for q in read('campaign.csv').to_dict('records'):record(q['measure'],**q)
        c=read('campaign.csv').set_index('measure').number
        record('delivery',gap=c.certificates_issued-c.certificates_delivered,delivered_pct=100*c.certificates_delivered/c.certificates_issued,share_indicator=100*c.recipients_under5/c.recipients,share_narrative=100*c.under5_narrative/c.certificates_issued_narrative)
        for q in read('historical_reach_summary.csv').query('design=="common"').to_dict('records'):record(q['outcome'],**q)
    if i=='08':
        for q in read('inputs/paired_changes.csv').query('sample=="all"').to_dict('records'):record(q['outcome'],**q)
        c=read('inputs/comparisons.csv').query("sample=='main' and comparison=='post' and unit in ('cell','cell_exp') and outcome in ('degree','college')")
        for row in c.to_dict('records'):record(row['unit']+' '+row['weights']+' '+row['outcome'],**row,points=100*row['change'])
        for row in read('inputs/paired_changes.csv').query('sample=="all_known"').to_dict('records'):record('known '+row['outcome'],**row,points=100*row['change'])
        a=read('inputs/annual_main.csv')
        for first,last in [(2015,2015),(2016,2018),(2019,2025)]:
            g=a[a.year.between(first,last)].sum()
            record(str(first),first=first,last=last,**g.drop(labels='year').to_dict(),**{k+'_pct':100*g[k]/g.n for k in ['degree','level','high','shs','college']})
    assert len(records)
    (d/'evidence.json').write_text(json.dumps(records,indent=2,allow_nan=False)+'\n')
    def esc(k):return k.replace('~','~0').replace('/','~1')
    reg=[]
    for group,items in records.items():
        for name,value in items.items():
            reg.append({'source':'evidence.json','selector':{'kind':'json-pointer','pointer':'/'+esc(group)+'/'+esc(name)},'value':value,'note':group+' | '+name})
    (d/'numeric_evidence.json').write_text(json.dumps({'schema_version':'ai-research-writing/numeric-evidence-v2','entries':reg},indent=2)+'\n')
    print(i,len(reg),'numeric entries')
for i in (sys.argv[1:] or [f'{n:02d}' for n in range(1,9)]): evidence(i)
