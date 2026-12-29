#!/usr/bin/env python3
"""Independent audit of four published contrasts. No individual observations.

Run with Python 3.9+ for CSV on stdout and counts on stderr. Optional positional
paths JENSEN.pdf NGUYEN.pdf verify hashes and, with PyMuPDF, all transcribed rows.
See Council earnings_information/PLAN.md. All arithmetic stays in printed units.
"""
import argparse
import csv
from decimal import Decimal as D
from hashlib import sha256
from math import erfc, sqrt
from pathlib import Path
import re
from statistics import NormalDist
import sys

PDF_SHA = (
    "40372b2601d90427e0400847100fef91962cad00d81c32f22ee8fb93aa595d5c",
    "41d2c086f8aa274d452483d7496af107975506601b4476391a251b31e0b7d864")
# id, citation, units, estimate, SE, expected direction (0 for descriptive only)
ROWS = (
    ("DR_premium", "Jensen IV A p534 self DiD", "RD$ 2001", "366", "29", 1),
    ("DR_return", "Jensen IV B p535 R2", "fraction", "0.042", "0.025", 1),
    ("MG_gap", "Nguyen 6 D p47 TG1 c2", "absolute return gap", "-0.149", "0.081", -1),
    ("MG_attend", "Nguyen 7 D p48 TG1 c1", "percentage points", "7.796", "4.93", 1),
    ("DR_complete", "Jensen IV B p535 R3", "fraction", "0.020", "0.024", 0),
    ("DR_years", "Jensen IV B p535 R3", "years", "0.18", "0.098", 0))
Z95 = NormalDist().inv_cdf(.975)


def verify_papers(paths):
    import pymupdf
    def page(path, digest, pages):
        if sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError("Different paper or version: "+str(path))
        with pymupdf.open(path) as doc:
            return [doc[p-1].get_text().replace("−","-") for p in pages]

    def pair(t, heading, number_of_columns, index):
        sub=t.split(heading,1)[1]
        # N estimates then N standard errors on the next lines.
        vals=re.findall(r"-?\d[\d,]*(?:\.\d+)?",sub)
        return vals[index], vals[index+number_of_columns]
    a,b=page(paths[0], PDF_SHA[0], [20,21])
    c,d=page(paths[1], PDF_SHA[1], [48,49])
    pairs=[pair(a.split("Expected earnings (self):")[1],"Implied perceived returns",5,4),
           pair(b,"Returned to school?",3,2),
           pair(c.split("Panel D")[1],"TG1 = Statistics",9,1),
           pair(d.split("Panel D")[1],"TG1 = Statistics",9,0),
           pair(b,"Completed secondary school?",3,2),
           pair(b,"Years of schooling completed",3,2)]
    if pairs != [r[3:5] for r in ROWS]:
        raise ValueError("Inspect source tables and text extraction order: "+repr(pairs))
    print("Both hashes and six pairs checked against the PDFs.",file=sys.stderr)


def half_digit(x):
    return D("0.5").scaleb(x.as_tuple().exponent)


def adjusted(p):
    # Holm step-down adjusted probabilities, sorted anew for each scenario.
    if len(p)!=4:
        raise ValueError("The family must contain four designated tests")
    out={}
    bound=0.
    for rank,k in enumerate(sorted(p,key=p.get)):
        bound=max(bound,(len(p)-rank)*p[k])
        out[k]=min(1.,bound)
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("papers",nargs="*",type=Path)
    args=parser.parse_args()
    if len(args.papers) not in (0,2):
        parser.error("Supply both PDFs in author order or neither")
    if args.papers:
        verify_papers(args.papers)
    w=csv.writer(sys.stdout,lineterminator="\n")
    w.writerow("case id citation units estimate se lo95 hi95 p2 holm_p holm_reject".split())
    for case,delta in (("printed",0),("cautious",-1),("favorable",1)):
        raw={}
        tests={}
        for k,cite,unit,b0,s0,direction in ROWS:
            b,s=D(b0),D(s0)
            b += (1 if b>0 else -1)*delta*half_digit(b)
            s -= delta*half_digit(s)
            x,y=float(b),float(s)
            prob=erfc(abs(x/y)/sqrt(2))
            raw[k]=[case,k,cite,unit,str(b) if delta else b0,str(s) if delta else s0,
                    x-Z95*y,x+Z95*y,prob]
            if direction:
                tests[k]=prob
        holm=adjusted(tests)
        passes=set()
        for k,_,_,_,_,direction in ROWS:
            extra=["",""]
            if direction:
                reject=holm[k]<=.05
                if reject and direction*float(raw[k][4])>0:
                    passes.add(k)
                extra=[holm[k],int(reject)]
            w.writerow(raw[k]+extra)
        joint=sum(all(k in passes for k in tests if k.startswith(country))
                  for country in ("DR","MG"))
        print(case,"Holm rejections",sum(t<=.05 for t in holm.values()),
              "of four. Jointly supported trials",joint,"of two.",file=sys.stderr)


if __name__=="__main__":
    main()
