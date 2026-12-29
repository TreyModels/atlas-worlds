"""Supplementary accounting checks after reading the aggregate country tables."""
import math
import compare as base

def main():
    base.check_protocol()
    names, records=base.load()
    rows,_=base.comparisons(names,records)
    # Indonesia starts in 2007 for this alternative to the smaller 2002–03 coverage.
    restricted={k:{w:m for w,m in rec.items() if w[0]>=2007}
                for k,rec in records.items() if k[0]=='IDN'}
    sub,_=base.comparisons({'IDN':names['IDN']},restricted)
    base.write('indonesia_2007.csv',[r for r in sub if r['analysis'] in ('endpoints','conditional')])
    out=[]
    # Exact product identity. Only use conditional estimates released by the survey script.
    for r in rows:
        if r['analysis']!='conditional':continue
        src=records[r['iso3'],r['age']]
        low=r['lower_metric']; high=r['pair'].split('_')[1]; ratio=r['upper_metric']
        initial,final=[src[(r['lower_'+year],r['lower_'+key])] for year,key in [('first','start'),('last','end')]]
        result=dict(iso3=r['iso3'],country=r['country'],pair=r['pair'],age=r['age'],
                    start=r['lower_start'],end=r['lower_end'])
        for group in ('top','bottom'):
            (a,b,c),(d,e,f)=[[wave[m][group] for m in (low,ratio,high)] for wave in (initial,final)]
            assert math.isclose(a*b/100,c,abs_tol=1e-6)
            assert math.isclose(d*e/100,f,abs_tol=1e-6)
            result[group+'_lower_component']=(d-a)*(e+b)/200
            result[group+'_conditional_component']=(e-b)*(a+d)/200
            result[group+'_total']=f-c
        for item in ['lower_component','conditional_component','total']:
            result['gap_'+item]=result['top_'+item]-result['bottom_'+item]
        assert math.isclose(result['gap_lower_component']+result['gap_conditional_component'],
                            result['gap_total'],abs_tol=1e-6)
        out.append(result)
    base.write('components.csv',out)
if __name__=='__main__':main()
