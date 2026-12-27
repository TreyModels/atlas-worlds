from lead_inputs import source, here, pd
import numpy as np

rows = []
def save(lead, frame):
    rows.append(frame.assign(lead=lead))

def adjust(frame):
    a = frame.sort_values("p").copy()
    rank = np.arange(1, len(a)+1)
    a["recomputed_holm"] = (a.p*(len(a)+1-rank)).cummax().clip(upper=1)
    a["bh"] = (a.p*len(a)/rank)[::-1].cummin()[::-1].clip(upper=1)
    return a

a = source(11)
for extra in (0, 1):
    p = (a.n_abs_ge_obs+1+extra)/(a.B_eff+1)
    save(11, a.assign(extra=extra, corrected=p, bonferroni=4*p))

save(12, source(12).query("threshold==0"))
save(12, source(12,"grade"))
a = source(12,"error")
a["largest_positive_error"] = a.max_cell_error_pp.where(a.median_low>0).groupby([a.group,a.metric]).transform("max")
save(12,a)

a = source(13).query("actor=='employer'").copy()
a["excludes"] = (a.low>0)|(a.high<0)
save(13,a)
print(a.query("country_fe").groupby("country_fe").agg({"slope":"count","excludes":"sum"}))

a = source(14)
a["p"] = a.p.fillna(1)
a = adjust(a)
assert np.allclose(a.recomputed_holm,a.holm_all.fillna(1))
save(14,a.query("service=='electricity' and stage=='tertiary'"))

a = source(15).query("stage=='all' and measure in ['during5','later10']")
save(15,a)
a = source(16)
a["excludes"] = (a.low>0)|(a.high<0)
a["sign_flip"] = a.groupby(["gap","school_delta","tax_delta","direction"]).slope.transform(lambda s:s.min()*s.max()<0)
save(16,a)
print(a.groupby(["sample","direction"])[["excludes","sign_flip"]].sum())

a = source(17).iloc[:2].copy()
for prefix in ("","within_"):
    for label,sign in (("lo",-1),("hi",1)):
        a[prefix+label] = a[prefix+"estimate"]+sign*1.96*a[prefix+"se"]
save(17,a)
a = adjust(source(17,"matrix"))
school = ["CR.1","CR.2","CR.3","GER.5T8"]
a["school_economy"] = a.early.isin(school)^a.late.isin(school)
print(a.groupby("school_economy").size(),a.query("bh<.05")[["early","late","gap","bh","holm"]])
save(17,a)

a = source(18)
print(a[a["sample"].str.startswith("omit")].groupby("early").r.agg(["min","max"]))
save(18,a)
a = source(19)
for sample,part in a.groupby("sample"):
    b = adjust(part)
    print(sample,b.query("recomputed_holm<.05")[["stage","early"]])
    save(19,b)
out = pd.concat(rows,ignore_index=True)
assert np.allclose(out.loc[out.lead.isin([17,19]),"recomputed_holm"],out.loc[out.lead.isin([17,19]),"holm"],equal_nan=True)
assert np.allclose(out.loc[(out.lead==11)&(out.extra==0),"corrected"],source(11).p_two_sided)
common = out.query("lead==19 and sample=='common'").pivot(index="stage",columns="early",values="r")
assert all(common.loc[stage,stage]>common.loc[stage,"productivity"] for stage in common.index)
out.to_csv(here/"results-11.csv",index=False)
