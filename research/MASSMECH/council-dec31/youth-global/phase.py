"""Country-specific and common rotation diagnostics for the period of exposure."""
from cohort_timing import prepare, root, loc, fit
import numpy as np
import pandas as pd
from pathlib import Path

rng=np.random.default_rng(62302)
draws=4999
years=np.arange(1994,2024)
offsets=np.arange(0,11)


def array(x,field):
    return loc[field].unstack('year').reindex(index=x,columns=years).to_numpy()


def design(x):
    d=x.copy()
    d=d[d.year.ge(2004)&d.year1.le(2023)&d.duration.le(6)]
    d=d.dropna(subset=['signal','late','before','gdp_log_0','gdp_change','base'])
    codes=sorted(d.code.unique())
    y=array(codes,'youth_u')
    a=array(codes,'adult_u')
    available=np.isfinite(y).all(axis=1)&np.isfinite(a).all(axis=1)
    codes=np.array(codes)[available]
    d=d[d.code.isin(codes)].copy().reset_index(drop=True)
    return d,codes,y[available],a[available]


def components(data):
    # Fixed annual average and country-specific trend; years are shared across countries.
    reg=np.column_stack([np.ones(len(years)),years-years.mean()])
    clean=data-data.mean(axis=0)
    smooth=(clean@np.linalg.pinv(reg).T)@reg.T
    residual=clean-smooth
    return data-residual,residual


def matrix(d,codes):
    i=pd.Categorical(d.code,categories=codes).codes.astype(int)
    a=np.zeros((len(d),len(codes)*len(years)))
    b=np.zeros_like(a)
    c=np.zeros_like(a)
    base=np.zeros_like(a)
    row=np.arange(len(d))
    for q,period in [(-1,'year'),(1,'year1')]:
        year=d[period].to_numpy()
        duration=d.duration.to_numpy()
        for k in [3,4,5]:
            for age in range(6):
                col=i*len(years)+year-k-age-years[0]
                a[row,col]+=np.where(duration>age,q/(15*duration),0)
                if period=='year':
                    base[row,col]+=np.where(duration>age,1/(3*duration),0)
        for offset in [8,9,10]:
            col=i*len(years)+year-offset-years[0]
            b[row,col]+=q/15
        for offset in [0,1,2]:
            col=i*len(years)+year-offset-years[0]
            c[row,col]+=q/15
    return a,b,c,base


def make_scores(d,exposures,raw,refit=False):
    # FWL after fixed controls. Retain baseline unemployment as an observed control.
    w=np.sqrt(1/d.groupby('code').code.transform('size').to_numpy())
    y=d.reported.to_numpy()*w
    controls=['base','gap','gdp_log_0','gdp_change','youth_u_0']
    if refit:controls=controls[:-1]
    x=np.column_stack([np.ones(len(d)),d[controls],pd.get_dummies(d.year,drop_first=True,dtype=float)])
    x=x*w[:,None]
    Q=np.linalg.qr(x,mode='reduced')[0]
    y=y-Q@(Q.T@y)
    z=[]
    for e in exposures:
        tmp=e*w[:,None]
        z.append(tmp-Q@(Q.T@tmp))
    def compare(h):
        values=[part@h for part in z]
        s,e,l,base=values
        if refit:
            denom=np.sum(base*base,axis=0)
            yf=y[:,None]-base*((base.T@y)/denom)
            s,e,l=[v-base*(np.sum(v*base,axis=0)/denom) for v in [s,e,l]]
            slopes=[np.sum(v*yf,axis=0)/np.sum(v*v,axis=0) for v in [s,e,l]]
            return np.column_stack([slopes[0],slopes[0]-(slopes[1]+slopes[2])/2])
        primary=(s.T@y)/np.sum(s*s,axis=0)
        pre=(e.T@y)/np.sum(e*e,axis=0)
        post=(l.T@y)/np.sum(l*l,axis=0)
        return np.column_stack([primary,primary-(pre+post)/2])
    true=compare(raw.reshape(-1,1))[0]
    return compare,true


def report(label,method,simulation,true):
    out=[]
    for j,metric in enumerate(['school_years','school_minus_adjacent']):
        values=simulation[:,j]
        p=(1+(np.abs(values)>=abs(true[j])).sum())/(len(values)+1)
        out.append(dict(sample=label,method=method,statistic=metric,actual=true[j],
                        mean_sim=values.mean(),std_sim=values.std(ddof=1),q025=np.quantile(values,.025),
                        q975=np.quantile(values,.975),draws=len(values),tail=p,
                        mcse=np.sqrt(p*(1-p)/(len(values)+1)) if not method.startswith('common') else np.nan))
    return out


def run(name,source):
    d,codes,y,a=design(source)
    print(name,len(codes),len(d))
    matrices=matrix(d,codes)
    assert np.allclose(matrices[0]@y.ravel(),d.signal)
    assert np.allclose(matrices[1]@y.ravel(),d.before)
    assert np.allclose(matrices[2]@y.ravel(),d.late)
    assert np.allclose(matrices[3]@y.ravel(),d.youth_u_0)
    estimate,true=make_scores(d,matrices,y)
    dynamic,new=make_scores(d,matrices,y,refit=True)
    assert np.allclose(new,true)
    print('observed',true)
    out=[]
    simout=[]
    n=len(codes)
    length=len(years)
    for label,raw,offset in [('country',y,0),('excess',y-a,a),('common',y,0),('sign',y,0)]:
        fitted,err=components(raw)
        fitted=fitted+offset
        if label=='common':
            h=np.column_stack([(fitted+np.roll(err,i,axis=1)).ravel() for i in range(1,length)])
            result=estimate(h)
            result2=dynamic(h)
        else:
            pieces=[]
            alternate=[]
            for start in range(0,draws,100):
                total=min(100,draws-start)
                if label=='sign':
                    signs=rng.choice([-1,1],size=(total,n,1))
                    history=fitted[None,:,:]+signs*err
                else:
                    shifts=rng.integers(0,length,size=(total,n,1))
                    idx=(np.arange(length)[None,None,:]+shifts)%length
                    history=fitted[None,:,:]+np.take_along_axis(err[None,:,:],idx,axis=2)
                values=history.reshape(total,-1).T
                pieces.append(estimate(values))
                alternate.append(dynamic(values))
            result=np.vstack(pieces)
            result2=np.vstack(alternate)
        records=report(name,label,result,true)
        records+=report(name,label+'_refit',result2,true)
        out.extend([dict(countries=n,windows=len(d),**r) for r in records])
        simout.append(pd.DataFrame(result,columns=['school_years','school_minus_adjacent']).assign(sample=name,method=label))
    return out,simout


def main():
    x=prepare()
    records=[]
    batches=[]
    for name,z in [('all',x),('same_program',x[x.same])]:
        rows,sim=run(name,z)
        records.extend(rows)
        batches.extend(sim)
    d=pd.DataFrame(records)
    d.to_csv(root/'phase.csv',index=False,float_format='%.8g')
    pd.concat(batches).to_csv(root/'phase_simulations.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    print(d[d.method.str.endswith('_refit')].round(4).to_string(index=False))


if __name__=='__main__':
    main()
