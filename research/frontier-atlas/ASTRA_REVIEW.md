# Prompt for Astra

Review the Atlas Worlds working paper and replication package on the `research/frontier-atlas-paper` branch of `TreyModels/atlas-worlds`. Start with `research/frontier-atlas/paper/paper.pdf`, then read `paper/paper.md`, `README.md`, and `paper/source-appendix.md` under the same project directory. Inspect the executable files under `model/` and use `paper/archive-index.csv` to locate the CSVs supporting each result. The exact original Ko, Koyama, and Sng working paper and instructions to fetch it are in `sources/README.md`.

Act as a skeptical social-science and computational reviewer:

1. Re-run `model/reproduce_paper.py` and `model/audit_equilibrium.py`. Check the inferred damage convention against working-paper Appendix A.6 and whether A.1’s collapse rule applies to the fixed-capital deviation in the A.3 no-threat subgame. Cross-check the journal version before extending a claim about the working paper to the published article.
2. Verify reported counts and denominators against the archived CSVs. Check seed pairing, the 50-year integration window, timing, attrition, and censoring. Check whether the equal-route-scale experiment changes both travel and frontier attenuation and whether the paper interprets that correctly.
3. Trace Tilly’s extraction and protection, the hydraulic cooperation test, Scott’s uneven state reach, and dynastic recognition to code. Flag results implied by rules or by mechanisms switched on after an outcome. Distinguish treasury windfalls, output damage, recurring taxes, and incentives to initiate conquest.
4. Review the China–Europe framing and citations, especially differences in map extent, synthetic yield proxies, political-unit resolution, crisis documentation, and state-count definitions. Identify alternative explanations that would change the conclusion.
5. Check each appendix equation against its exact code path. Distinguish exploratory scenario evidence from model replication, historical calibration, and validation.

Return ranked findings with severity, a file and line or table reference, a remedy or decisive comparison, and what you successfully reproduced. End with the strongest defensible contribution and the main remaining publication risk.
