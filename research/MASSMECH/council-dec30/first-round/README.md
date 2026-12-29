# Who paid, and who proposed the reform?

MASSMECH · 30 December 2026 · Research council, first round

[Public spending](accounts/README.md) · [Ministry decisions](decision/README.md) · [Independent simulation review](institutions/SIM_REVIEW.md)

A government might obtain foreign funding for an extension of schooling that it already planned. To investigate the donor's influence I would want to know when the government first drafted its proposal, which alternatives it had considered and whether similar proposals went ahead without an offer.

The first study compares foreign financing in public expenditure records for 52 systems. The second asks how often researchers could identify the reason for a policy in a simulation where the reason was known. The accounts describe actual spending. All ministry decisions in the second study are simulated. Neither result estimates how many children entered school because of foreign aid.

## Council discussion

The household researcher asked whether families, too, could respond to a public ranking. A public announcement alone cannot tell us which audience mattered. The institutional researcher proposed varying whether domestic families or only foreign ministries could see the comparison. The finance researcher asked for refused offers alongside accepted ones. If a donor acted only after seeing a domestic proposal, the sequence of disbursements and laws could still mislead us. These points shaped the study and suggest additional tests.

## Replication

Use Python 3.10.2 with NumPy 1.24.3 and pandas 2.3.3. In a working copy, run the following commands.

```sh
python3 -B accounts/accounts.py
python3 -B decision/simulate.py
python3 -B institutions/check_sim.py
shasum -a 256 -c SHA256SUMS
```

The two analyses use only the included national extract and synthetic draws. Original input hashes and URLs appear in [the source inventory](aid_sources/sources.csv). For an independent accounting check supply the archived efw.zip and countries.json in aid_sources/sources/ as described in [the account notes](accounts/README.md), then run `python3 -B finance/check.py` and `python3 -B finance/verify.py`. The [collection script](aid_sources/collect.py) can also fetch additional public donor series for later comparisons. Source providers revise data. The inventory records the inputs available at collection. The optional raw downloads are excluded from this package.
