"""Decompose survey schooling gains and test national schooling-to-urban timing over longer horizons."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from textbook_audit import OUT, estimate

INDICATORS={'primary':'comp_prim_v2','lower_secondary':'comp_lowsec_v2',
            'upper_secondary':'comp_upsec_v2','tertiary_attendance_18_22':'attend_higher_1822'}


def residence(raw, mirror):
    urban=pd.DataFrame(json.loads((mirror/"urban.json").read_text()), columns=["code","year","share"]).set_index(["code","year"]).share/100
    base=['iso_code','survey','year','category','location','region_group']
    fields=[i+k for i in INDICATORS.values() for k in ['_m','_no']]
    d=pd.read_csv(raw/'upper-secondary-mechanisms-dec26/wide_apr2026.csv',usecols=base+fields,
                  encoding='latin1',low_memory=False)
    d=d[d.category.isin(['Location','Total']) & d.survey.isin(['DHS','MICS'])].copy()
    d['place']=d.location.where(d.category=='Location','Total')
    out=[]
    for stage,ind in INDICATORS.items():
        sub=d.dropna(subset=[ind+'_m',ind+'_no','iso_code','year','survey'])
        w=sub.pivot(index=['iso_code','year','survey','region_group'],columns='place',values=[ind+'_m',ind+'_no'])
        v=w[ind+'_m'].copy()
        n=w[ind+'_no']
        v=v[n[['Rural','Urban']].min(axis=1).ge(100) & (n.Total-n.Urban-n.Rural).abs().le(1)].dropna()
        assert v.apply(lambda c:c.between(0,1)).all().all()
        v['gap']=v.Urban-v.Rural
        v['share']=(v.Total-v.Rural)/v.gap.where(v.gap.abs()>=.02)
        for gap in [0,.02,.05]:
            keep=v if gap==0 else v[v.gap.abs().ge(gap)&v.share.between(0,1)]
            pairs=[]
            for (iso,survey,region),g in keep.reset_index().groupby(['iso_code','survey','region_group']):
                g=g.sort_values('year')
                first,last=g.iloc[0],g.iloc[-1]
                years=last.year-first.year
                if years<5:continue
                row=dict(stage=stage,gap_min=gap,code=iso,survey=survey,region=region,first=int(first.year),
                         last=int(last.year),span=years,urban_pp=100*(last.Urban-first.Urban),
                         rural_pp=100*(last.Rural-first.Rural),total_pp=100*(last.Total-first.Total))
                if gap>0:
                    u=.5*(first.share+last.share)
                    row['place_mix_pp']=100*(last.share-first.share)*(first.gap+last.gap)/2
                    row['within_places_pp']=u*row['urban_pp']+(1-u)*row['rural_pp']
                    ext0=urban.get((iso,first.year),np.nan)
                    ext1=urban.get((iso,last.year),np.nan)
                    row['all_age_wdi_mix_pp']=100*(ext1-ext0)*(first.gap+last.gap)/2
                    assert abs(row['total_pp']-row['place_mix_pp']-row['within_places_pp'])<1e-7
                pairs.append(row)
            # One longest within-program comparison per country, tie -> later endpoint, then DHS.
            f=pd.DataFrame(pairs).sort_values(['code','span','last','survey'],ascending=[True,False,False,True])
            out.append(f.drop_duplicates('code'))
    pairs=pd.concat(out,ignore_index=True)
    pairs.to_csv(OUT/'urban_residence_pairs.csv',index=False,float_format='%.6f')
    summary=[]
    for (stage,gap),g in pairs.groupby(['stage','gap_min']):
        for region,q in [('All',g),*g.groupby('region')]:
            row=dict(stage=stage,gap_min=gap,region=region,systems=len(q),first=q['first'].min(),last=q['last'].max(),
                     median_span=q.span.median(),both_rise=((q.urban_pp>0)&(q.rural_pp>0)).sum(),
                     total_rise=(q.total_pp>0).sum(),avg_gain_pp=q.total_pp.mean())
            if gap>0:
                row.update(avg_mix_pp=q.place_mix_pp.mean(),avg_within_pp=q.within_places_pp.mean(),
                           mix_fraction_of_mean_gain=q.place_mix_pp.sum()/q.total_pp.sum() if abs(q.total_pp.sum())>.001 else np.nan)
                available=q.dropna(subset=['all_age_wdi_mix_pp'])
                row['wdi_systems']=len(available)
                row['avg_wdi_mix_pp']=available.all_age_wdi_mix_pp.mean()
                if len(available) and abs(available.total_pp.sum())>.001:
                    row['wdi_mix_fraction_of_mean_gain']=available.all_age_wdi_mix_pp.sum()/available.total_pp.sum()
            summary.append(row)
    pd.DataFrame(summary).to_csv(OUT/'urban_residence_summary.csv',index=False,float_format='%.6f')


def timing(raw,mirror):
    def load(name):
        f=pd.DataFrame(json.loads((mirror/(name+'.json')).read_text()),columns=['code','year','value'])
        return f.pivot(index='code',columns='year',values='value')
    urban,income=load('urban'),np.log(load('gdppc_log').where(lambda v:v>0))
    hist=raw/'education-onset/history'
    h=pd.read_stata(hist/'LeeLee_v1.dta',convert_categoricals=False).query("sex=='MF'")
    codes=pd.read_csv(hist/'episodes.csv')[['country','code']].drop_duplicates()
    h=h.merge(codes,on='country',validate='many_to_one')
    rows=[]
    for variable in ['pri','sec','ter']:
        school=h.pivot(index='code',columns='year',values=variable)
        for horizon in [5,10,20]:
            for direction in ['school_first','urban_first']:
                a,b=(school,urban) if direction=='school_first' else (urban,school)
                frames=[]
                for t in range(1965,2011,5):
                    endpoints=[t-5,t,t+horizon]
                    # Both sets of outcomes are required only to 2010 for reverse comparisons.
                    source=pd.concat([a.reindex(columns=endpoints[:2]).set_axis(['a0','a1'],axis=1),
                                      b.reindex(columns=endpoints).set_axis(['b0','b1','b2'],axis=1),
                                      income[t-5].rename('income')],axis=1).dropna()
                    frames.append(source.rename_axis('code').reset_index().assign(year=t))
                f=pd.concat(frames,ignore_index=True)
                f=f.assign(x=(f.a1-f.a0)/10,y=f.b2-f.b1,prior=f.b1-f.b0)
                # One common calendar grid across horizons and directions as a sensitivity.
                for sample,d in [('all',f),('1965_1990',f[f.year<=1990])]:
                    for baseline in ['early','early_and_growth']:
                        controls=['a0','b0','income']+(['prior'] if baseline=='early_and_growth' else [])
                        q=d[['x','y','code','year',*controls]]
                        fit=estimate(q,controls,False)
                        rows.append(dict(stage=variable,horizon=horizon,direction=direction,sample=sample,
                                         baseline=baseline,**{k:fit[k] for k in ['systems','windows','estimate','low','high','p_slope_zero']}))
    results=pd.DataFrame(rows)
    for _,g in results.groupby(['direction','sample','baseline']):
        p=g.p_slope_zero.sort_values()
        results.loc[p.index,'holm_p_9']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
    results.to_csv(OUT/'urban_long_timing.csv',index=False,float_format='%.6f')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    ap.add_argument('--mirror',required=True,type=Path)
    args=ap.parse_args()
    residence(args.raw,args.mirror)
    timing(args.raw,args.mirror)
