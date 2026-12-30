import pandas as pd,numpy as np
from scipy.stats import t
p=pd.read_csv('labour_panel.csv')
def fit(s,mode):
    X=np.column_stack([np.ones(len(s)),s.dx/10,s.year-2010,s.x0,s.y0])
    n,k=X.shape
    m=s.iso.nunique()
    if m<5 or n<=k or np.linalg.matrix_rank(X)<k:return None
    weights=1/s.groupby('iso').iso.transform('size').values
    inv=np.linalg.pinv(X*np.sqrt(weights[:,None]))*np.sqrt(weights)
    beta=inv@s.dy.values
    scores=pd.Series(inv[1]*(s.dy.values-X@beta)).groupby(s.iso.values).sum()
    se=np.sqrt((scores**2).sum()*m/(m-1)*(n-1)/(n-k))
    half=t.ppf(.975,m-1)*se
    return dict(n=n,countries=m,slope=beta[1],lo=beta[1]-half,hi=beta[1]+half)
