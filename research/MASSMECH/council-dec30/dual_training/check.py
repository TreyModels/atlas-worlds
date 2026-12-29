"""Independent arithmetic check by Jules. Run python3 -B check.py >check.txt.
Source: Crépon and Premand (2025), https://doi.org/10.1093/restud/rdae094
Table 2, note 33 and Online Appendix Table A11 column 3 (printed p. 23).
Transcriptions are in thousandths. The program reads no other files.
"""
from statistics import NormalDist

# In each row the numeric entries follow printed columns 1 through 6.
# Youth formal/traditional/total, then firms formal/traditional/total.
# The adjusted values here are Romano-Wolf FWER, not the FDR row.
data = {
    "current": {
        "effect": (490,-125,365,787,-174,613),
        "se":     (18,14,22,65,149,172),
        "mean":   (18,161,179,58,1512,1570),
        "fwer":   (0,0,0,0,218,1)
    },
    "starts": {
        "effect": (712,-185,528,1398,-318,1080),
        "se":     (16,16,21,96,178,208),
        "mean":   (38,225,263,188,1942,2130),
        "fwer":   (0,0,0,0,95,0)
    }
}
# (effect, standard error, mean when supplied, FWER when supplied, table n)
roster = (464,362,3693,None,674)
incumbents = (-154,239,None,None,None)
sample = {"youth":1661, "firm":674}
categories = ("formal","traditional","total")
normal = NormalDist()
m = sum(len(panel["effect"]) for panel in data.values())+2
assert m == 14
z0 = normal.inv_cdf(0.975)
z = normal.inv_cdf(1 - 0.05/(2*m))


def numeric(v):
    return "-" if v is None else f"{v/1000:.3f}"


def limits(b, radius):
    return ((b-radius)/1000, (b+radius)/1000)


def sign(pair):
    return "rise" if pair[0]>0 else "fall" if pair[1]<0 else "unresolved"


def span(pair):
    return f"[{pair[0]:+.9f}, {pair[1]:+.9f}]"


def emit(label,b,se,mean,p,n):
    point = limits(b, z0*se)
    joint = limits(b, z*(se+0.5)+0.5)
    print(label, n if n is not None else "-", *map(numeric,(mean,b,se,p)),
          span(point),span(joint),sign(joint))
    return joint


def reconcile(label,total,first,second):
    delta = total - first - second
    # Three independent roundings at half a thousandth each.
    print(label, numeric(total), numeric(first), numeric(second), numeric(delta),
          "within" if abs(delta)*2 <= 3 else "OUTSIDE")


print("Jules | published aggregate replay | https://doi.org/10.1093/restud/rdae094")
print("Table 2. Youth units are probability differences, firm units are apprentices per firm.")
print("Current means participation at midline for youth, post-assignment arrivals still present for firms.")
print("Starts count entry by midline including entrants who left. Both are assignment comparisons.")
print("Pointwise z",z0,"simultaneous z",z,"effects",m)
print("Pointwise intervals use printed estimates and SEs. Joint intervals pad both by half a thousandth.")
print("Reported FWER applies within the published families. Printed 0.000 values are rounded.")
print("Row N_source control_mean effect SE FWER pointwise95 joint95 direction")
intervals = {}
for endpoint,panel in data.items():
    for j in range(6):
        pop = "youth" if j<3 else "firm"
        kind = categories[j%3]
        intervals[endpoint,pop,kind] = emit(
            f"{endpoint}/{pop}/{kind}/col{j+1}",
            *(panel[field][j] for field in ("effect","se","mean","fwer")),sample[pop])
emit("A11/firm/all-at-midline/col3",*roster)
emit("note33/firm/pre-existing-still-present",*incumbents)

print("\nJoint decision. Full replacement contradicted if formal and total both rise.")
for endpoint in data:
    for pop in sample:
        result = [sign(intervals[endpoint,pop,c]) for c in categories]
        print(endpoint,pop,*result,"contradicted" if result[0]==result[2]=="rise" else "not established")

print("\nStarts minus current, Table 2. Difference and joint bounds, opposite endpoints.")
for j in range(6):
    pop = "youth" if j<3 else "firm"
    kind = categories[j%3]
    a,b = intervals["starts",pop,kind]
    c,d = intervals["current",pop,kind]
    diff = (a-d,b-c)
    print(pop,kind,numeric(data["starts"]["effect"][j]-data["current"]["effect"][j]),
          span(diff),sign(diff))
print("These are contrasts of assignment effects, not leaver counts or conditional retention.")

print("\nRounding check. Total, first, second, total minus both, tolerance 0.0015.")
for endpoint,panel in data.items():
    for pop,offset in (("youth",0),("firm",3)):
        for key in ("effect","mean"):
            x,y,t = panel[key][offset:offset+3]
            reconcile(f"{endpoint}/{pop}/{key}",t,x,y)
reconcile("A11 minus Table 2 upper col6 and note 33",roster[0],
          data["current"]["effect"][5],incumbents[0])
print("""
The roster estimate and the two effects in note 33 fail this arithmetic check.
The employer module measures the whole roster. Table 2 uses apprentice histories.
No corrected value or additional outcome is inferred.

Article sections 2, 4 and 5 and notes 7-8, 16, 18, 22 and 28-34.
Seven urban sites. Firms volunteered positions. Applicants passed a motivation screen.
Of 1,842 eligible youth, 10 had deterministic assignment by trade and locality
and were excluded. Section 2 reports 911 assigned treatment and note 8 reports
921 controls. Note 16 instead mentions 914 treated. Of 731 firms, 361 were selected.
Midline in March-June 2016 averaged 20 months after launch. Duration varied
between 12 and 24 months. Finishing a short course need not mean dropping out.
Response rates were 90.7% for youth and 92.2% for firms. Closures and lost
baseline information complicate follow-up despite balanced response rates.
Table 2 and A11 report 674 firms as survey sources. Section 4.5 says 667 in OLS.
Note 33 gives no independent denominator. Exact regression samples remain unclear.
Youth estimates use inverse assignment weights and trade-by-locality strata.
Firm estimates adjust for locality and sector. Both use robust standard errors.
Youth formal status includes PEJEDEC or AGEFOP. Firm histories identify formal
apprentices. Control firms also report some such entries. The measures do not
identify the same people. Recall and crossovers may affect the comparisons.
The normal intervals do not correct for survey loss, spillovers or shared markets.
The experiment bundled matching, subsidy, training and certification.
It does not isolate a price effect, family spending or a nationwide increase.""")
