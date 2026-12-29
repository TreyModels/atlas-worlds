"""Optional refresh of all aggregate WIDE inputs from the two prior MASSMECH releases."""
from pathlib import Path
import hashlib
import shutil
import sys
import pandas as pd

HERE = Path(__file__).resolve().parent
def run(root):
    sat = root/'dhs-saturation'
    cells = root/'dhs-wealth-transitions/wide/cells.csv'
    sources = [sat/'inputs.csv', sat/'predictions.csv', cells]
    digests = [hashlib.sha256(p.read_bytes()).hexdigest() for p in sources]
    assert digests[0] == 'cefb23ceb3a2211b656ca9d5d83f2c20e7f2fa65c3c0dd87f417aa111df571b2'
    assert digests[2] == 'df6a56115f2353f224ac163d85d8045d361deff62318a5cb882009b6cfb487d8'
    shutil.copyfile(sources[0], HERE/'inputs.csv')
    a = pd.read_csv(sources[0])
    p = pd.read_csv(sources[1]).query("model == 'logit'")
    assert len(p) == 99
    p[['iso3','stage','start','end','predicted','boundary_start']].to_csv(
        HERE/'prior_predictions.csv', index=False, float_format='%.9f')
    s = pd.read_csv(cells).rename(columns={'metric':'stage'})
    s = s[(s.survey=='DHS') & s.gap.notna() & (s.minimum_count>=50)]
    s = s.merge(a[['iso3','stage','start','end']], validate='many_to_one')
    s = s[s.year.between(s.start,s.end)]
    assert not s.duplicated(['iso3','stage','year']).any()
    s = s[s.groupby(['iso3','year']).stage.transform('nunique')==3].copy()
    assert (s.groupby('iso3').year.nunique()>=2).all()
    s[['iso3','year','stage','top','bottom','minimum_count']].to_csv(
        HERE/'waves.csv', index=False, float_format='%.9f')
    (HERE/'sources.sha256').write_text(''.join(x+'  '+str(y.relative_to(root))+'\n' for x,y in zip(digests,sources)))

if __name__=='__main__':
    run(Path(sys.argv[1]).expanduser() if len(sys.argv)>1 else HERE.parent)
