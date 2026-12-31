"""Separate a bigger graduating class from a change in reported destinations."""
from data import *
from itertools import product
def run():
    d=pd.read_csv(root.parent/'china-degrees'/'graduates.csv').set_index('year')
    d['college']=d.short_graduates+d.academic_bachelor+d.vocational_bachelor
    d['total']=d.college+d.graduate_degrees
    d['high_school']=pd.Series({2019:7892500,2023:8604100})
    d['vocational_ex_technical']=pd.Series({2019:2199600+481900+1268900,2023:4154500})
    d['upper_secondary']=d.high_school+d.vocational_ex_technical
    d['secondary_source']=pd.Series({2019:'https://www.moe.gov.cn/jyb_sjzl/sjzl_fztjgb/202005/t20200520_456751.html',2023:'https://www.moe.gov.cn/jyb_sjzl/sjzl_fztjgb/202410/t20241024_1159002.html'})
    d=d.join(pd.read_csv(root.parent/'youth-studies'/'china_graduates.csv').set_index('year')[['awaiting_work','further_study','both_work','confirmed']])
    d=d.join(pd.read_csv(root.parent/'china-tertiary'/'labour.csv').set_index('year')[['lf','unemployed','youth_u']])
    d.to_csv(root/'china.csv',float_format='%.9g')
    rows=[]
    scenarios=[]
    for start,end in [(2019,2023),(2021,2023)]:
        a,b=d.loc[start],d.loc[end]
        extra=b.total-a.total
        w0,w1=a.awaiting_work/100,b.awaiting_work/100
        delta=b.unemployed-a.unemployed
        size=extra*w0
        rate=b.total*(w1-w0)
        assert abs(size+rate-(b.total*w1-a.total*w0))<1
        rows.append(dict(start=start,end=end,graduates0=a.total,graduates1=b.total,extra=extra,
            youth_unemployed_change=delta,waiting0=a.total*w0,waiting1=b.total*w1,size_at_first_rate=size,
            rate_at_last_count=rate,size_midpoint=extra*(w0+w1)/2,rate_midpoint=(b.total+a.total)/2*(w1-w0),
            size_share=100*size/delta,rate_share=100*rate/delta,combined_share=100*(size+rate)/delta))
        for label,additional in [('all_tertiary',extra),('short_and_bachelor',b.college-a.college),
                                 ('short_only',b.short_graduates-a.short_graduates)]:
            for active,jobless in product([.25,.5,.75,1],[.2,.3,.4,.6,1]):
                n=additional*active
                rate0=(b.unemployed-n*jobless)/(b.lf-n)
                pp=100*(b.unemployed/b.lf-rate0)
                scenarios.append(dict(start=start,end=end,group=label,additional=additional,
                     active=active,jobless=jobless,rate_difference=pp,share=100*pp/(b.youth_u-a.youth_u)))
    pd.DataFrame(rows).to_csv(root/'waiting.csv',index=False,float_format='%.9g')
    pd.DataFrame(scenarios).to_csv(root/'scenarios.csv',index=False,float_format='%.9g')
    print(pd.DataFrame(rows).round(2).to_string(index=False))
    print(pd.DataFrame(scenarios).query("start==2019 and group=='all_tertiary' and ((active==.5 and jobless==.4) or (active==1 and jobless==1))").round(2))
    print(d.loc[[2019,2023],['upper_secondary','college','total','awaiting_work','both_work','further_study']])
if __name__=='__main__':run()
