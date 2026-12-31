"""Separate the response of participation from the association with subsequent completion."""
from cohort_timing import prepare, root, assess
import numpy as np
import pandas as pd


def main():
    cases=prepare()
    records=pd.read_csv(root.parent/'completion'/'pairs.csv.gz',low_memory=False)
    records=records[(records.edition=='nov')&(records.stage=='upper')&(records.source=='reported')&(records.program=='all')]
    fields=['code','year0','year1','net0','net1','net_mid0','net_mid1','gross0','gross1','clean0','clean1']
    x=cases.merge(records[fields],left_on=['code','year','year1'],right_on=['code','year0','year1'],validate='1:1')
    for k in ['net','net_mid','gross']:
        x[k+'_entry']=x[k+'0']
        x[k+'_change']=x[k+'1']-x[k+'0']
    x.to_csv(root/'participation_pairs.csv',columns=['code','year','year1','same','signal','base','reported',
                        'net_entry','net_change','net_mid_entry','net_mid_change','gross_entry','gross_change','clean0','clean1'],
                        index=False,float_format='%.8g')
    rows=[]
    for key in ['net','net_mid','gross']:
        needed=[key+'_entry',key+'_change']
        for name,z in [('all',x),('same_program',x[x.same]),('clean',x[x.clean0 & x.clean1]),
                       ('prior_2020',x[x.year1.lt(2020)]),('LMIC',x[x.code.isin(
                        pd.read_csv(root/'panel.csv.gz').query("income_group!='High income countries'").code)])]:
            sample=z.dropna(subset=needed).copy()
            for label,controls in [('base',[]),('initial',[key+'_entry']),('with_change',needed)]:
                for row in assess(sample,label,['signal'],controls):
                    rows.append(dict(scope=name,indicator=key,outcome='completion',**row))
                for row in assess(sample,label,['signal'],controls,fixed=True):
                    rows.append(dict(scope=name,indicator=key,outcome='completion_fixed',**row))
            a=sample.copy()
            a['reported']=a[key+'_change']
            for row in assess(a,'response',['signal'],[key+'_entry']):
                rows.append(dict(scope=name,indicator=key,outcome='participation',**row))
            for row in assess(a,'response',['signal'],[key+'_entry'],fixed=True):
                rows.append(dict(scope=name,indicator=key,outcome='participation_fixed',**row))
    d=pd.DataFrame(rows)
    d.to_csv(root/'participation.csv',index=False,float_format='%.8g')
    print(d.query("scope=='all' and outcome in ['completion','participation']").round(3).to_string(index=False))
    print(d.query("scope=='same_program' and outcome in ['completion','participation'] and indicator=='net'").round(3).to_string(index=False))


if __name__=='__main__':
    main()
