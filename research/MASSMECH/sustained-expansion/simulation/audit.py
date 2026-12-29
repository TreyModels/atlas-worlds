"""Reconstruct published contrasts and checks from aggregate CSVs."""
from collections import defaultdict
from experiment import HERE, KEYS, MODES, OUTCOMES, csv, gzip, write_table, check_digest

def read(name):
    opener=gzip.open if name.endswith('.gz') else open
    with opener(HERE/name,'rt',encoding='utf8') as f:
        return list(csv.DictReader(f))

def key(r,n=8):
    return tuple(r[k] for k in KEYS[:n])

def value(r,k):
    return float(r[k])

def close(x,y):
    assert abs(x-y)<2e-7,(x,y)

def audit():
    for f in ('CODE.sha256','PROTOCOL.sha256','DIAGNOSTIC.sha256'):
        check_digest(f)
    rows=read('all_settings.csv.gz')
    central=read('central.csv')
    tracks=read('annual.csv.gz')
    det=read('noise.csv')
    alt=read('pathways.csv')
    assert len(tracks)==len(central)*29==29*3*3*7*9
    assert len(rows)==108*3*7*9 and len(det)==len(alt)==324
    index={key(r):r for r in rows}
    assert len(index)==len(rows)
    annual=defaultdict(dict)
    for r in tracks:
        close(value(r,'gap'),value(r,'treated')-value(r,'control'))
        annual[key(r)][int(r['year'])]=r
    for r in central:
        assert r==index[key(r)]
        history=annual[key(r)]
        for t in (4,5,14,29):
            close(value(history[t],'gap'),value(r,'G'+str(t)))
        for field,col in [('treated','treated_growth'),('control','untreated_growth'),('gap','A')]:
            close(sum(value(history[t],field) for t in range(25,30))/5-value(history[4],field),value(r,col))
        close(value(r,'late_minus_first_five'),value(r,'late')-sum(value(history[t],'gap')
               for t in range(5,10))/5)
    enrol={}
    for r in rows:
        close(value(r,'A'),value(r,'late')-value(r,'G4'))
        close(value(r,'A'),value(r,'treated_growth')-value(r,'untreated_growth'))
        close(value(r,'A_sd')/32,value(r,'A_mcse'))
        total,index0=[index[key(r,6)+(m,r['outcome'])] for m in ('full','none')]
        close(value(r,'G4'),value(total,'G4'))
        close(value(r,'full_minus_mode_A'),value(total,'A')-value(r,'A'))
        close(value(r,'vs_none_A'),value(r,'A')-value(index0,'A'))
        if r['outcome']=='enrolment':
            enrol[key(r,7)]=r
            for t in (0,1,2):
                expected=all(value(r,col)-2*value(r,col+'_mcse')>threshold
                             for col,threshold in [('G4',0),('A',t),('treated_growth',0),('vs_none_A',t)])
                assert expected==bool(int(r['pass'+str(t)]))
            if r['mode']=='none':
                assert value(r,'A')<0
    for r in det:
        original=enrol[key(r,6)+('full',)]
        for col in ('A','G4','treated_growth','untreated_growth','vs_none_A','pass1'):
            close(value(r,col),value(original,col))
        close(value(r,'quiet_untreated_growth'),0)
        for prefix,col in [('treated_','treated_growth'),('control_','untreated_growth')]:
            close(value(r,col),value(r,prefix+'midpoint')+value(r,prefix+'minus_mismatch'))
    for r in alt:
        close(value(r,'variant_A')-value(r,'reference_A'),value(r,'variant_minus_reference_A'))
        close(value(r,'variant_untreated_growth'),value(r,'reference_untreated_growth'))
    codes=['G4','late','A','A_mcse','treated_growth','untreated_growth','vs_none_A','vs_none_A_mcse']
    fieldnames=KEYS[:1]+['pulse']+codes+MODES[1:]+['pass1']
    compact=[]
    for r in central:
        if r['mode']=='full' and r['outcome']=='enrolment':
            compact.append([r[k] for k in ['level','pulse']+codes]+
                           [enrol[key(r,6)+(m,)]['A'] for m in MODES[1:]]+[r['pass1']])
    write_table('enrolment.csv',fieldnames,compact)
    groups=defaultdict(list)
    for r in det:
        for dims in ((),('level',),('strength',),('start',),('environment',),('pulse',),
                     ('level','pulse'),('strength','environment')):
            groups[tuple(r[k] if k in dims else 'all' for k in ('level','strength','start','environment','pulse'))].append(r)
    out=[]
    for label,group in sorted(groups.items()):
        full=[enrol[key(r,6)+('full',)] for r in group]
        successes=[r for r in group if r['pass1']=='1']
        out.append(list(label)+[len(group)]+[sum(int(r[col]) for r in full) for col in ('pass0','pass1','pass2')]
           +[sum(int(r['quiet_pass1']) for r in group),sum(int(r['quiet_pass1']) for r in successes),
             sum(value(r,'untreated_growth')<0 for r in successes)]
           +[sum(int(enrol[key(r,6)+(m,)]['pass1']) for r in successes) for m in MODES[1:]])
    write_table('counts.csv',['level','strength','start','environment','pulse','tested','pass0','pass1','pass2',
                 'quiet_pass1','pass_both','control_down_among_passes']+MODES[1:],out)
    print('Verified',len(rows),'outcome rows including',len(central),'central rows and',len(tracks),'annual contrasts.')
    print('Checked',len(det),'noise comparisons and',len(alt),'fresh pathway comparisons.')

if __name__=='__main__':
    audit()
