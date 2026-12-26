import numpy as np
from impute import M

def pool(b,W,groups):
    B=np.var(b,ddof=1);U=np.mean(W);V=U+(1+1/M)*B
    frac=(1+1/M)*B/V if V>0 else 0.
    df_o=(groups-1)*(groups)/(groups+2)*(1-frac)
    df=1/(frac**2/(M-1)+1/max(df_o,1e-6))
    return b.mean(),np.sqrt(V),df,frac,np.sqrt(B/M)
