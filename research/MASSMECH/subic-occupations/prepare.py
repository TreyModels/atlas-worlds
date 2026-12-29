import pandas as pd
import classify as c
from hashlib import sha256

d = pd.read_pickle('../private.pkl')
misread = r'^(?:MALE|FEMALE|MUST|WITH|CAN|SHOULD|AT LEAST|GRADUATE|PREFERABLY|A GRADUATE|ATLEAST|AGE|WILLING|KNOWLEDGE|QUALIFICATIONS|JOB DESCRIPTION|[0-9]+ YEARS|COLLEGE INSTRUCTORS?)\b'
d['invalid'] = d.firm.str.contains(misread) | d.title.str.contains(misread.replace('MALE|FEMALE|','').replace('|COLLEGE INSTRUCTORS?',''))
d['description'] = d.text.map(c.normalized)
d['mixed_roles'] = d.description.str.contains(r'\.\s+(?:\*\s*)*(?:cashiers?|company driver|hr staff|posting clerk|painter)\s+(?:male|female)\b')
d.loc[d.mixed_roles,'description'] = d.loc[d.mixed_roles,'description'].str.split(r'\.\s+(?:\*\s*)*(?:cashiers?|company driver|hr staff|posting clerk|painter)\s+(?:male|female)\b').str[0]
d['occupation'] = d.title.map(dict((t,c.occupation(t)) for t in d.title.unique()))
d['site'] = d.description.map(c.geography)
d['copy'] = d.description.map(lambda x:sha256(x.encode()).hexdigest())
processed = pd.DataFrame([c.education(s) for s in d.description.unique()],index=d.description.unique())
d = d.join(processed,on='description')
d.loc[d.description.eq(''),'floor']='empty'
d['period'] = d.year.map(lambda y: 'pre' if y==2015 else 'transition' if y<2019 else 'post')
d.loc[d.firm.eq('PETRON FREEPORT CORP') & d.title.eq('CASHIER') & d.date.eq('2015-07-24'),'floor']='college_level'
d['multiple'] = d.duplicated(['url','firm','title'],keep=False)
d['conflict'] = d.groupby(['url','firm','title']).floor.transform('nunique')>1
d.loc[d.conflict,'floor']='conflict'
d = d.sort_values(['date','url','firm','title','copy']).drop_duplicates(['url','firm','title'])
d['cell'] = d.firm+'|'+d.title
d['repeat'] = d.duplicated(['cell','copy','period'])
d['exp_signal'] = d.experience & ~d.exp_optional
d.to_pickle('../coded.pkl')
print(pd.crosstab(d.floor,d.period))
print(pd.crosstab(d.site,d.period))
print(pd.crosstab(d.occupation,d.period))
print(d.groupby('period')[['repeat','multiple','conflict','senior','junior','k12']].sum())
