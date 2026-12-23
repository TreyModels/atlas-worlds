import itertools
import math
import statistics as st


def mcse(values):
    return st.stdev(values)/math.sqrt(len(values)) if len(values)>1 else None


def sign_flip(values):
    n=len(values)
    if not 0<n<=16: raise ValueError('Expected 1 to 16 paired units')
    observed=abs(st.mean(values))
    return sum(abs(sum(s*x for s,x in zip(signs,values))/n)>=observed-1e-12
               for signs in itertools.product((-1,1),repeat=n))/(2**n)


def holm(pvalues):
    adjusted=[0.]*len(pvalues)
    running=0.
    for rank,i in enumerate(sorted(range(len(pvalues)),key=lambda i:pvalues[i])):
        running=max(running,min(1.,(len(pvalues)-rank)*pvalues[i]))
        adjusted[i]=running
    return adjusted
