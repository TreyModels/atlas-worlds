"""Rebuild input.csv.gz from national aggregates in a local MASSMECH tree."""
from pathlib import Path
import hashlib, sys, gzip
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
FILES = ['motor-test/aggregate.csv.gz', 'persistence-hysteresis/premiums.csv',
         'persistence-hysteresis/government/spending.csv',
         'motor-test/OPRI_reported.csv.gz', 'motor-test/SDG_reported.csv.gz']
LEVELS = {'primary': ('1','20062'), 'upper_secondary': ('3','20070'), 'tertiary': ('5T8','25053')}
KEY = ['code','year']

def main(root):
    checks = ''.join(hashlib.sha256((root/f).read_bytes()).hexdigest()+'  '+f+'\n' for f in FILES)
    manifest = HERE/'SOURCES.sha256'
    if manifest.is_file():
        assert checks == manifest.read_text(), "National source hashes differ"
    else:
        manifest.write_text(checks)
    a,w,g,op,sd = [pd.read_csv(root/f, low_memory=False) for f in FILES]
    # The last two extracts supply flags only. Confirm the corresponding values.
    u = pd.concat([op,sd],ignore_index=True).rename(columns={'COUNTRY_ID':'code','YEAR':'year'})
    u = u.set_index(['INDICATOR_ID']+KEY)
    assert u.index.is_unique
    out = []
    for stage,(level,id_) in LEVELS.items():
        label = 'secondary' if stage=='upper_secondary' else stage
        z = a[a.stage.eq(level)&a.year.between(1998,2024)].copy()
        assert z.code.str.fullmatch('[A-Z]{3}').all()
        assert z.groupby('code').year.nunique().eq(27).all()
        assert z.groupby('code').region.nunique().eq(1).all()
        z['P'] = z.private_share.where(z.private.notna() & z.public.notna())
        z = z[KEY+['region','roll','age','income','private_share','public_share','P','hhGDP']].set_index(KEY)
        for col,id_tag in [('roll',id_),('age','SAP.'+level),('hhGDP','XGDP.FSHH.FFNTR'),
                           ('private_share','ETOIP.'+level+'.PR'),('public_share','ETOIP.'+level+'.PU')]:
            orig = u.loc[id_tag].reindex(z.index)
            np.testing.assert_allclose(orig.VALUE, z[col], equal_nan=True, rtol=1e-12)
            z[col+'_flag'] = (orig.QUALIFIER.fillna('')+' '+orig.MAGNITUDE.fillna('')).str.strip()
        wage = w[w.definition.eq('monthly_'+label)][KEY+['premium','source','notes']]
        state = g[g.stage.eq(label)][KEY+['real_total','population','flag']]
        z = z.join(wage.set_index(KEY),validate='one_to_one').join(state.set_index(KEY),validate='one_to_one')
        z = z.rename(columns={'premium':'W','hhGDP':'H','flag':'spend_flag'})
        z['stage'] = stage
        out.append(z.reset_index())
    full = pd.concat(out,ignore_index=True).sort_values(['stage','code','year'])
    assert not full.duplicated(['stage']+KEY).any()
    assert full.H.dropna().ge(0).all()
    payload = full.to_csv(index=False,float_format='%.15g').encode()
    packed = gzip.compress(payload,mtime=0)
    (HERE/'input.csv.gz').write_bytes(packed)
    print(len(full),'national rows.',hashlib.sha256(payload).hexdigest(),'uncompressed SHA256')

if __name__=='__main__':
    main(Path(sys.argv[1]))
