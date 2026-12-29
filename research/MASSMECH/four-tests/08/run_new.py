"""Run with Python 3.10+. See README.md. Never load an untrusted pickle."""
import argparse
from pathlib import Path
import hashlib
import re
import pandas as pd
import numpy as np

def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()

def eligible(path):
    d = pd.read_pickle(path)
    d = d.loc[~d.invalid & ~d.floor.isin(['empty','conflict']) & d.site.ne('external_signal')].copy()
    assert len(d)==32559
    d['job_id'] = d.cell.map(lambda x: digest(x)[:12])
    d['firm_id'] = d.firm.map(lambda x: digest(x)[:12])
    d['college'] = d.floor.isin(['college_level','degree'])
    d['degree'] = d.floor.eq('degree')
    d['narrow_degree'] = d.degree & d.explicit_degree
    d['high'] = d.floor.eq('generic_complete')
    return d

def sample(d):
    # Priority A, G, S, C, U. All other requirements outside this exercise.
    d = d[d.period.isin(['pre','post'])].copy()
    d['code'] = np.select([d.alternative,d.high,d.floor.isin(['senior_complete','junior_complete']),
                           d.college,d.floor.isin(['unmentioned','unclear','preference_only'])],
                          ['A','G','S','C','U'],default='-')
    d['key'] = (d.url+'|'+d.job_id).map(lambda x: digest('08|'+x))
    firms=set()
    chosen=[]
    for (period,code), g in d[d.code!='-'].sort_values('key').groupby(['period','code']):
        years=set()
        for _ in range(min(4,len(g))):
            order = 2*g.firm_id.isin(firms).astype(int)+g.year.isin(years).astype(int)
            i = order.idxmin()
            chosen.append(i)
            firms.add(g.at[i,'firm_id'])
            years.add(g.at[i,'year'])
            g=g.drop(i)
    selected=d.loc[chosen].copy()
    selected['mask']=selected.key.map(lambda x:digest('recode|'+x)[:8])
    assert selected['mask'].is_unique
    return selected.sort_values('mask')

def blind(selected,path):
    # Keep output outside the public directory. Check manually for identifying text.
    with path.open('x') as stream:
        for row in selected.itertuples():
            txt=re.sub(r'\b(?:please submit|how to apply|for submission|closing date|interested applicants|for inquiries|contact us)\b.*','',row.description)
            for name in (row.firm,row.title):
                txt=txt.replace(name.lower(),'[...]')
            txt=re.sub(r'\S*@\S*|https?://\S+|\d{4,}','[...]',txt)
            print(row.mask,txt,file=stream)

def audit(d,archive,assessment):
    m=pd.read_csv(archive/'matched.csv')
    cells=pd.read_csv(archive/'cells.csv')
    cycles=pd.read_csv(archive/'cycle_references.csv')
    keys=['period','job_id','floor']
    pd.testing.assert_series_equal(d.groupby(keys).size(),cells.groupby(keys).ads.sum(),check_names=False)
    flags=d.senior|d.junior|d.k12
    assert sorted(zip(d[flags].url,d[flags].job_id))==sorted(zip(cycles.url,cycles.job_id))
    jobs=d.groupby(['job_id','period']).size().unstack().dropna(subset=['pre','post'])
    assert set(m.job_id)==set(jobs.index)
    base=d.query("period=='pre'").groupby('job_id').high.all()
    ids=set(base[base].index)&set(jobs.index)
    f=m[m.job_id.isin(ids)]
    continuous=set(f.loc[f.post_high.eq(1),'job_id'])
    assert ids==set(m.loc[m.pre_high.eq(1),'job_id'])
    assert (len(f),f.firm_id.nunique(),len(continuous))==(40,24,26)
    end=d.loc[d.period.eq('post')].copy()
    rows=[]
    for title,group in [('always',continuous),('initial',ids),('other_matches',set(m.job_id)-ids),
                        ('other_titles_same_firms',set(end[end.firm_id.isin(f.firm_id)].job_id)-ids),
                        ('later',set(end.job_id)),('baseline',set(d.loc[d.period.eq('pre'),'job_id']))]:
        frame=d[d.period.eq('pre' if title=='baseline' else 'post') & d.job_id.isin(group)]
        mention=frame.senior|frame.junior|frame.k12
        specified=frame.floor.isin(['senior_complete','junior_complete'])
        rows.append([title,len(group),frame.firm.nunique(),len(frame),frame.high.sum(),
                     mention.sum(),frame[mention].job_id.nunique(),frame[mention].firm_id.nunique(),
                     specified.sum(),frame[specified].job_id.nunique(),frame.senior.sum(),frame.junior.sum()])
    pd.DataFrame(rows,columns='group jobs firms ads generic mentions jobs_mention firms_mention minima jobs_min senior junior'.split()).to_csv('inputs/cycle_audit.csv',index=False)
    p=end[end.job_id.isin(ids)]
    extra=r'\b(?:old|new|former|previous)\s+(?:secondary|high|curricul\w*|educ\w*|system|hs)|\b(?:junior|senior|curricul\w*|grade|jhs|shs|gr\.?\s*(?:10|12)|k[ –-]*(?:to)?\s*12)\b|(?:10|12|ten|twelve)[ -]+years? of (?:school|educ)'
    assert not p.description.str.contains(extra).any(), 'Read new matches and update profile decisions'
    frame=d[d.job_id.isin(m.job_id) & d.period.isin(['pre','post'])].copy()
    footer=r'\b(?:all applicants are advised to submit|for submission of (?:job )?applications|please submit|for those who do not have access|how to apply|interested applicants)\b'
    frame['footer']=frame.description.str.contains(footer)
    frame['body']=frame.description.str.split(footer,regex=True).str[0].str.strip(' .:-')
    frame['duty']=frame.body.str.contains(r'\b(?:duties|responsibilit\w*|responsible for|job description|perform\w*|maintain\w*|operat(?:e|es|ing)|repair\w*|install\w*|assist\w*|inspect\w*)\b')
    measures=['college','degree','narrow_degree','exp_signal','duty','footer']
    out=[]
    for group,chosen in [('all',set(m.job_id)),('initial',ids),('always',continuous)]:
        z=frame[frame.job_id.isin(chosen)]
        exact=z.groupby(['job_id','body']).period.nunique()
        copies=exact[exact.eq(2)].index.get_level_values(0).nunique()
        for mode,col in [('all',None),('no_repeats','description'),('no_footer_repeats','body')]:
            v=z if not col else z.drop_duplicates(['job_id','period',col])
            g=v.groupby(['job_id','period'])[measures].mean().unstack()
            for var in measures:
                diff=g[var].post-g[var].pre
                out.append([group,mode,var,len(g),copies,v.period.eq('pre').sum(),v.period.eq('post').sum(),
                            g[var].pre.mean(),g[var].post.mean(),diff.mean(),diff.gt(0).sum(),diff.lt(0).sum()])
    pd.DataFrame(out,columns='group mode indicator jobs any_shared_body n_pre n_post pre post diff up down'.split()).to_csv('inputs/wording_audit.csv',index=False,float_format='%.8f')
    out=[]
    for tag,j in [('all_generic',continuous),('mixed',set(f.loc[f.post_high.gt(0),'job_id'])-continuous),
                  ('none',set(f.loc[f.post_high.eq(0),'job_id']))]:
        v=p[p.job_id.isin(j)]
        out.append([tag,len(j),len(v),v.high.sum(),v.floor.eq('trade').sum(),v.floor.eq('generic_level').sum(),
                    v.floor.isin(['unmentioned','unclear']).sum(),v.groupby('job_id').floor.apply(lambda s:s.eq('trade').all()).sum()])
    pd.DataFrame(out,columns='generic_after jobs ads generic trade level unresolved trade_only_jobs'.split()).to_csv('inputs/followup.csv',index=False)
    if assessment:
        s=sample(d)
        r=s.merge(pd.read_csv(assessment,dtype=str),on='mask',validate='one_to_one',how='outer')
        assert r.label.isin(list('AGSCUX')).all() and r.code.notna().all()
        print('Mask audit, sampled firms and years',s.firm.nunique(),s.year.nunique())
        pd.crosstab([r.period,r.code],r.label).to_csv('inputs/masked.csv')

def replay():
    read=lambda n:pd.read_csv('inputs/'+n+'.csv')
    c=read('cycle_audit').set_index('group')
    v=read('wording_audit')
    u=read('followup')
    a=read('masked').set_index(['period','code'])
    r=read('public_routes')
    j=read('public_matches').set_index('class')
    pos=read('public_positions')
    assert len(pos)==9 and pos['item'].is_unique
    assert (pos.appearances_after==pos[['sep_page','oct_page']].notna().sum(axis=1)).all()
    for group,items in pos.groupby('class'):
        paired=items.sep_row.notna() & items.oct_row.notna()
        stable=(items.office_before=='Rating') & (items.office_after=='Rating')
        assert list(j.loc[group])==[items.sep_row.count(),items.oct_row.count(),paired.sum(),len(items),stable.sum()]
    assert (j.sep_2025+j.oct_2026-j.both==j.unique).all()
    assert j.unique.sum()==12 and j.unique.iloc[:3].sum()==9
    assert j.loc['college_to_grade12','stable_rating']==2
    print('Public matches',j.to_string(),sep='\n')
    print('Grade 12 mentions with a Grade 10 + trade alternative', list(zip(r.trade,r.trade+r.g12)))
    assert c.loc['initial','jobs']==u.jobs.sum()==40
    assert c.loc['initial','ads']==u.ads.sum()==223
    assert c.loc['initial','mentions']==0 and c.loc['baseline','senior']==0
    assert (u.ads==u.generic+u.trade+u.level+u.unresolved).all()
    assert u.generic.sum()==c.loc['initial','generic']
    assert np.allclose(v.post-v.pre,v['diff'],atol=2e-8)
    assert c.loc['initial','generic']==186
    assert c.loc['always','ads']==139
    assert (r[['g10','g12','trade','other']].sum(axis=1)==r.posts).all()
    for k,g in a.groupby(level='period'):
        print('Masked agreements',k,sum(row[code] for (_,code),row in g.iterrows()),'of',g.values.sum())
    assert a.values.sum()==36
    print(c.to_string())
    print(u.to_string(index=False))
    print(v.query("mode=='all' or (group=='all' and indicator in ['college','degree'])").to_string(index=False))
    print(r.to_string(index=False))
    print('Share with a two-year difference if all ambiguous jobs treated alike, extremes',
          0,1,'or',1-u.trade_only_jobs.sum()/40,'upper if trade-only treated as closed to all three')
    plot(u,r)

def plot(u,r):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    ink='#162e42'
    plt.rcParams.update({'pdf.fonttype':42,'text.color':ink,'font.size':9})
    fig,ax=plt.subplots(figsize=(6.1,2.46))
    ax.axis('off')
    ax.set(xlim=(0,100),ylim=(-.6,5.2))
    ax.text(0,4.82,'Subic Bay',weight='bold',fontsize=10)
    ax.text(100,4.82,'40 recurring jobs',ha='right')
    for y,name,n in zip([4,3.28,2.56],['Generic in every later notice','Generic in some','Generic in none'],u.jobs):
        ax.text(0,y,name,va='center')
        for i in range(n):
            ax.add_patch(Rectangle((43+2*i,y-.21),1.66,.42,color='#12665e',lw=0))
        ax.text(100,y,str(n),ha='right',va='center',weight='bold')
    ax.axhline(1.94,color='#bbbbbb',lw=.65)
    ax.text(0,1.35,'Public posts',weight='bold',fontsize=10)
    ax.text(100,1.35,'Two central office vacancy lists',ha='right')
    for x,lab in [(0,'List'),(32,'Grade 10'),(50,'Grade 12'),(69,'Trade routes'),(86,'Other'),(100,'Total')]:
        ax.text(x,.66,lab,ha='left' if x==0 else 'right',weight='bold',fontsize=8.6)
    for y,row in zip([.06,-.51],r.itertuples()):
        for x,val in zip([0,32,50,69,86,100],[row.date,row.g10,row.g12,row.trade,row.other,row.posts]):
            ax.text(x,y,str(val),ha='left' if x==0 else 'right')
    fig.subplots_adjust(left=.01,right=.99,top=.99,bottom=.05)
    fig.savefig('figures/routes.pdf',metadata={'CreationDate':None})
    plt.close(fig)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['archive','coded','assessment','mask']:
        p.add_argument('--'+name,type=Path)
    args=p.parse_args()
    if args.coded:
        d=eligible(args.coded)
        if args.mask:
            blind(sample(d),args.mask)
        if args.archive:
            audit(d,args.archive,args.assessment)
    replay()
