# Why did firms provide no training?

An employer who has recruited qualified staff may see little reason to train them. When the European survey asked why firms provided no training, it allowed employers to say both that their existing staff had the skills they needed and that they preferred to recruit people who already had those skills. How often must the same employers have given both answers?

The European continuing vocational training survey asked these questions of enterprises that provided neither courses nor other forms of continuing vocational training in 2020. In Slovenia, 89.8% cited adequate skills among existing employees and 56.0% cited recruitment. If the two answers came from separate groups, together they could account for no more than 100% of those enterprises. Even allowing for rounding, **45.7% to 56.05% of the weight in the Slovenian estimates must be common to both answers**. [Slovenia's documentation](https://ec.europa.eu/eurostat/cache/metadata/EN/trng_cvt_sims_si.htm) reports complete item response and a common enterprise weighting procedure. The calculation concerns the survey estimates. Sampling uncertainty could change the range for the population.

## How common was that pattern?

I compared the two percentages in the [Eurostat table](https://doi.org/10.2908/trng_cvt_02s) for each of the 26 systems with two unflagged estimates. In 18, the published figures require overlap if both percentages use the same base. The other eight permit entirely separate groups. Luxembourg illustrates the difference. There, 27.1% cited adequate skills and 56.0% cited recruitment. The share citing both could lie anywhere from zero to 27.15%.

An employer might answer one question and skip the other. For each question I allowed a specified fraction of the enterprise weight to be missing and let all those answers go either way. The people answering the two questions could differ. The scenarios show how much the common-base assumption matters.

| Maximum weight omitted per question | Systems requiring overlap | Systems permitting separate groups |
|---|---:|---:|
| 0% | 18 | 8 |
| 10% | 16 | 10 |
| 30% | 9 | 17 |

These are assumptions about missing weight. [Eurostat's flags](https://ec.europa.eu/eurostat/cache/metadata/EN/trng_cvt_esms.htm) do not tell us how much weight was missing. The metadata and country examples support a common target population. I could not verify identical response patterns or weighting for every national table. The archive lacks the joint sampling information needed for population inference. The [source review](../review/cvts_scope.md) describes the national evidence.

## What did recruitment mean?

A manager could prefer to recruit a trained worker and hire nobody that year. Someone hired for an existing skill could have learnt it at another firm. In the [questionnaire](https://ec.europa.eu/eurostat/cache/metadata/Annexes/trng_cvt_sims_rs_an_1.pdf#page=10), the recruitment option combines qualifications, skills and competences. The answers leave open whether the employer required a diploma, hired someone with more education or paid for a new school place.

The [separate OECD comparison](../employer_module/README.md) asks about training among firms that did and did not report skills gaps. The training survey [hosted the OECD module](https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=49), so the two comparisons share a source. The national percentages for employers who provided no training cannot tell us which of them also reported a skill gap. Measuring the pressure that employers placed on schools would require evidence about whom they sought, what they required and whether schools responded.

## Coverage and calculations

The study covers enterprises employing at least ten people in the economic activities covered by CVTS 6. The table lists 30 participating systems and a blank historical row for the United Kingdom. Ireland and Finland have low-reliability flags. France lacks the recruitment estimate. Including Sweden, whose estimates carry a break in series, gives 19 of 27 requiring overlap at face value, 17 at 10% omissions and nine at 30%. EU totals are excluded. I counted each eligible system once.

Let A and B denote the shares citing adequate skills and recruitment respectively. For a reported proportion p and a maximum missing fraction q, I used the range

    L(p) = (1 − q) × max(0, p − 0.0005)
    H(p) = (1 − q) × min(1, p + 0.0005) + q

The rounding allowance corresponds to half the final digit reported in percentage points. The smallest possible share citing both is max(0, L(A) + L(B) − 1). The largest is min(H(A), H(B)). Taking complements gives the bounds for each reason alone and neither. Each endpoint is feasible separately. They need not all occur together. The tipping percentage gives the smallest maximum omission per question that would permit zero overlap. [Mira's independent calculation](../review/household_on_recruitment.md) checks feasible combinations directly.

## Reproduction

Run these commands from this folder with Python 3. Keep the adjacent review folder in place to run the independent check.

    python3 -B bounds.py --source source/trng_cvt_02s-2020.json
    python3 -B verify.py
    shasum -a 256 -c SHA256SUMS

The source file is an unmodified [Eurostat JSON-stat extract](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/trng_cvt_02s?lang=en&time=2020), table trng_cvt_02s, last updated 18 December 2025, retrieved 30 December 2026 Shanghai time. © European Union, [Eurostat reuse terms](https://ec.europa.eu/eurostat/help/copyright-notice). The script selects the two reasons and total size category, keeps flags, calculates the bounds and summarises the comparisons. Omitting the source argument requests the current file. A changed digest stops the replay.

[Plan](PLAN.md) · [All published pairs and exclusions](results/coverage.csv) · [All four combinations and tipping points](results/bounds.csv) · [Six scenarios](results/summary.csv)
