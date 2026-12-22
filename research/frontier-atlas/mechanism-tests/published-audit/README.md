# Published-version audit

The 2014 no-threat takeover deviation reproduces. It does **not** automatically carry over to the published 2018 model. The published paper drops the old explicit rival-collapse allocation rule, stipulates a border within the capitals, and assumes properties of an abstract border function. The particular takeover used in the existing audit crosses the rival capital. Treating that as a legal full-continent acquisition would reinstate the 2014 rule rather than audit the published formulation as written.

## Version and access

The author-hosted file at https://markkoyama.github.io/Papers/unified_china_europe.pdf has the journal masthead, February2018 volume59 number1, printed pages285–327, and43PDFpages. It is the version of record associated with https://doi.org/10.1111/iere.12270 . It is cached outside the repository at `/tmp/kks-published2018.pdf`; source SHA256 and byte counts are in `sources.json`. The June2014 working paper is separately hashed. No full copyrighted PDF is included here.

The instructor-hosted `Ko-Koyama-Sng-2017.pdf` has68PDFpages in the web index and author-manuscript pagination. It is not the journal-layout43-page version. Direct retrieval failed hostname certificate verification; no TLS bypass was used. The author-hosted journal file supplies the stronger provenance.

## Equations and rules checked

* **2014 AppendixA.1, printed p27, PDFp29:** local strength has a zero floor. The border between capitals follows equality of the quadratic strength expressions. A regime collapses when rival spending exceeds its spending plus beta times squared capital separation; the winner then receives the whole continent. The strict-inequality cases leave equality at the collapse boundary unspecified. The audit uses a positive epsilon and therefore does not depend on that tie.
* **2014 AppendixA.3, printed pp30–32, PDFpp32–34:** the no-threat symmetric candidate follows first-order conditions in the interior coexistence branch. In coordinates L and R measured from the same left origin, write d=R−L. Then d=(y/(4 theta beta²))^(1/3), M=y/(4 beta theta d), L=(1−d)/2 and R=(1+d)/2. This coordinate convention avoids ambiguities caused by right-frontier distances in the paper.
* **Published section3.1, pp293–294, PDFpp9–10:** c(M)=theta M²; local military strength is max{M−beta t²,0}. Equation(1), p294, uses quadratic equality to locate the border between capitals. Section3.2/p295 uses a two-stage capital-location and investment game and restricts attention to a symmetric equilibrium. Section3.1 explicitly takes the number of regimes as given rather than modeling their emergence.
* **Published AppendixA.3.1, p312, PDFp28, and AssumptionA.2, p313, PDFp29:** the abstract border b lies in [Gl,Gr], with monotonicity, concavity and symmetry restrictions. This is not the 2014 discontinuous allocation of the whole continent after a rival-capital overrun.
* **Published LemmaA.1 and proof, pp315–316, PDFpp31–32:** conditions are stated as first-order equations for an abstract border function and interior symmetric capital positions. The 2014 explicit parametric lemma and its collapse rule are not repeated unchanged. Footnote21 on p295 retains parametric threshold expressions involving the cubic-root term, so the interior calculation is still relevant, but it does not supply the omitted global overrun allocation.

The published parametric equality cannot locate a border between the capitals for every unrestricted investment pair. The abstract border assumptions do not specify the same off-interior game as the old collapse rule. This is a scope or completion issue worth stating precisely, not a verified profitable published-version deviation. A capital-clipped equality border below is an analyst-defined illustration, not a claimed textual repair or a proof of the published general equilibrium.

## Independent numerical check

`python3 research/frontier-atlas/mechanism-tests/published-audit/audit.py`

Using the earlier audit parameters y=1500, beta=100, theta=1 gives d=0.3347164750, L=0.3326417625, R=0.6673582375, and candidate spending11.2035118664. Candidate payoff is624.4813218596. The 2014 takeover threshold is22.4070237328. Spending1e−7 above that threshold yields997.9252829570 under the2014 full-takeover rule, a gain of373.4439610974. This independently reproduces the earlier624.48-to997.93 comparison.

At that deviation the raw equality border is0.6673582390, beyond R=0.6673582375. A whole-continent border of1 is also outside the published abstract border domain. Consequently the profitable2014 deviation is not a valid counterexample to the published abstract-border game without adding a rule that the publication does not provide.

As a diagnostic only, clipping the equality border to [L,R] gives a deviation payoff498.9626392378, below624.4813218596. At these fixed capitals the clipped function's interior payoff is a concave quadratic, maximized at the candidate spending; after saturation the territorial gain stops while spending costs rise. This illustrates that the old failure depends on how the game allocates land after a rival-capital overrun. Clipping creates flat tails that violate the published strict-monotonicity condition there, so it does not establish that all published assumptions are jointly satisfied.

## Claim limits and other version changes

The defensible finding is: **the2014 equilibrium candidate fails under its own explicit collapse rule at the audited parameters; the same numerical deviation does not establish failure of the2018 published formulation.** No replacement equilibrium is solved here. No positive-threat proposition is validated or invalidated by this computation. The published abstract formulation's global completion remains unresolved.

The inherited `checkpoint/audit_original.py` is mainly a package/table audit plus numerical integrals; it does not itself implement the no-threat global-deviation check. This new independent script supplies that calculation and labels the allocation convention.

The published paper also materially changes historical scope: section2.1/p288 defines Western Europe as west of the Hajnal line and China proper as the agricultural zone, rather than the much broader current simulation windows. Its AppendixA.5/p322 explicitly discusses Byzantine survival under multiple threats and distinguishes that surviving state from a hegemonic empire. These statements require revising any account suggesting the authors ignored Byzantium. They do not determine whether their historical characterization is persuasive.
