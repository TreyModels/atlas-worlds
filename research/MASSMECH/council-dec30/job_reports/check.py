"""Independent hand transcription. Run python3 check.py [bassi.pdf carranza.pdf]."""
import math,sys,hashlib
from pathlib import Path
from statistics import NormalDist

if sys.argv[1:]:
    digests = ['aa882a310cd23da7a2c726f10b1c8a6bdffe461ee9b0bced2168101547518b91',
               '9fbceda905958df7745cd0847f6d71aca33acfc1c24fdb4f85e16f128624ef94']
    assert [hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in sys.argv[1:]]==digests
# Table 3, p.3565, columns 3,4,9,11. Public, private, direct two-sided equality p.
za={'search':(.051,.047,.701),'report':(.699,.290,.000),
    'employment':(.052,.011,.002),'earnings_ihs':(.337,.162,.028)}
# Uganda pp.490,498,493. T3 c1, T6 c1, T4 c6. At z=0 then interaction.
ug={'belief':(.117,.084),'belief_x':(.264,.097),'hire':(-.001,.034),
    'hire_x':(-.025,.035),'study':(.038,.020),'study_x':(-.016,.019)}
def pvalues(shift):
    # shift +1 yields less evidence, -1 more evidence. All three-decimal inputs.
    h=shift*.0005
    p={k:min(1,max(0,v+h*(1 if v else 2))) for k,(_,_,v) in za.items()}
    for k,(b,se) in ug.items():
        p[k]=math.erfc(max(0,abs(b)-h)/(se+h)/math.sqrt(2))
    return p
def holm(p):
    # Equivalent to the descending-rank step-down rule with monotone adjustment.
    assert len(p)==10
    return {k:min(1,max(q*sum(x>=q for x in p.values()) for q in p.values() if q<=v))
            for k,v in p.items()}
cases=[pvalues(i) for i in (-1,0,1)]
bounds=[holm(p) for p in cases]
z=NormalDist().inv_cdf(.975)
print('outcome estimate lo95 hi95 rawP Holm_min Holm_print Holm_max')
for k in cases[1]:
    if k in za:
        a,b,_=za[k]
        row=[a-b,float('nan'),float('nan')]
    else:
        b,se=ug[k]
        row=[b,b-z*se,b+z*se]
    assert bounds[0][k]<=bounds[1][k]<=bounds[2][k]
    print(k,*('%.8f'%v for v in [*row,cases[1][k],*(case[k] for case in bounds)]))
