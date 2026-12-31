from run268 import *
from scipy.special import logit
d=pd.read_csv(Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv',encoding='latin1',low_memory=False)
stages=['comp_prim_1524','comp_lowsec_1524','comp_upsec_2029','comp_higher_4yrs_2529']
v=d.query("category=='Wealth' and survey in ['DHS','MICS']").copy()
v['q']=v.wealth.str[-1].astype(int)
v=v.drop_duplicates(['survey','iso_code','year','q'],keep=False)
v=v.rename(columns={'iso_code':'code','survey':'program'})
for s0 in stages:
    x=v[s0+'_m'].where(v[s0+'_no'].ge(50)&v[s0+'_m'].between(0,1))
    v[s0]=100*x
    v[s0+'_odds']=logit((x*v[s0+'_no']+.5)/(v[s0+'_no']+1))
v=v[['code','year','program','q']+stages+[i+'_odds' for i in stages]]
v.to_csv(out/'wealth_input.csv.gz',index=False)
def batches():
    for j in range(3):
        for scale in ['','_odds']:
            x=stages[j]+scale
            y=stages[j+1]+scale
            for programme in ['DHS','MICS','combined']:
                a0=v if programme=='combined' else v[v.program==programme]
                w=a0.pivot(index=['code','year','program'],columns='q',values=[x,y]).dropna().reset_index()
                w=w.sort_values(['code','year','program'])
                w=w[~w['code'].astype(str).add('_').add(w['year'].astype(str)).duplicated()].reset_index(drop=True)
                raw=w.year.copy()
                g=w.groupby('code')
                gap1=w.year-g.year.shift(1)
                gap2=g.year.shift(-1)-w.year
                gap3=g.year.shift(-2)-g.year.shift(-1)
                first=w[x]
                next0=w[y]
                gain=(first-first.groupby(w.code).shift(1)).div(gap1,axis=0)
                pre=(next0-next0.groupby(w.code).shift(1)).div(gap1,axis=0)
                post=(next0.groupby(w.code).shift(-1)-next0).div(gap2,axis=0)
                future=(next0.groupby(w.code).shift(-2)-next0.groupby(w.code).shift(-1)).div(gap3,axis=0)
                z=pd.DataFrame(dict(code=w.code,year=5*(raw//5),program=w.program))
                z['switch']=((g.program.shift(1)!=w.program)|(g.program.shift(-1)!=w.program))
                z['earlier']=raw-gap1
                z['later']=raw+gap2
                z['last']=raw+gap2+gap3
                unit='log odds/year' if scale else 'pp/year'
                prefix=programme+' '+stages[j]+' → '+stages[j+1]+' '
                rich=first[5] if not scale else 100/(1+np.exp(-first[5]))
                previous=rich.groupby(w.code).shift(1)
                exposures=[(147,'Q5 gain',arm(gain[5])),(148,'Q1–3 catching Q5',arm(gain[[1,2,3]].mean(axis=1)-gain[5])),
                  (151,'Q5 gain, sustained',flag((gain[5]>0)&(first[5].groupby(w.code).shift(-1)>=first[5]),(gain[5]<=0)&(first[5].groupby(w.code).shift(-1).notna()))),
                  (153,'high initial Q5',flag(previous>=80,previous<80)),(156,'Q5 rise',arm(gain[5]))]
                for cut in [60,70,80,90]:
                    exposures.append((146,'Q5 crosses '+str(cut),flag((previous<cut)&(rich>=cut),(previous<cut)&(rich<cut))))
                for q in range(1,6):
                    exposures.append((149,'Q'+str(q)+' catches Q5' if q<5 else 'Q5 outpaces Q1–3',arm(gain[q]-gain[5] if q<5 else gain[5]-gain[[1,2,3]].mean(axis=1))))
                if programme=='combined':exposures.append((154,'programme switch',flag(z.switch,~z.switch)))
                for i,label,arm0 in exposures:
                    z['arm']=arm0
                    for q in [1,2,3,4,5]:
                        z['pre']=pre[q]
                        z['post']=post[q]
                        if i==149 and label.startswith('Q'+str(q)+' '):continue
                        if i==156:z['post']=future[q]
                        test(i,prefix+label+' Q'+str(q),z,unit,kind='nonoverlap' if i==156 else 'adjacent',note='Five-year survey calendar bins, annualized changes. Repeated cross sections.')
                z['arm']=arm(gain[[1,2,3]].mean(axis=1)-gain[5])
                for q in range(1,5):
                    z['pre']=pre[5]-pre[q]
                    z['post']=post[5]-post[q]
                    test(150,prefix+'Q5 minus Q'+str(q),z,unit,kind='adjacent')
                    z['post']=future[5]-future[q]
                    test(155,prefix+'Q5 minus Q'+str(q),z,unit,kind='nonoverlap')
                if j==1 and not scale:
                    z['arm']=flag(next0[1].groupby(w.code).shift(1)<5,next0[1].groupby(w.code).shift(1)>=5)
                    z['pre']=(next0[5]-next0[1]).groupby(w.code).shift(1)
                    z['post']=next0[5]-next0[1]
                    test(152,prefix+'Q1 below 5%, point gap',z,'pp',kind='levels')
                    odds=logit((next0/100).clip(.001,.999))
                    z['pre']=(odds[5]-odds[1]).groupby(w.code).shift(1)
                    z['post']=odds[5]-odds[1]
                    test(152,prefix+'Q1 below 5%, log odds gap',z,'log odds',kind='levels')
                z['arm']=flag(gain[5]>0,gain[5]<=0)
                z['pre']=pre[5]-pre[1]
                z['post']=post[5]-post[1]
                test(155,prefix+'Q5 minus Q1 shared date',z,unit,kind='adjacent')
batches()
pd.DataFrame(results).to_csv(out/'wealth.csv',index=False)
pd.DataFrame(audit).to_csv(out/'wealth_support.csv',index=False)
pd.concat(details).to_csv(out/'wealth_cases.csv.gz',index=False)
print(len(results),len(audit))
