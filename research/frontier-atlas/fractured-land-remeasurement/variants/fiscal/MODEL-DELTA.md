# Fiscal integration variant

Retain the recovered full world map, productive potential, adjacency, preferred parameters, conflict initiation, geography, secession and random draws. The fiscal arm changes the resources available to the existing conflict allocation formulas.

The regional model collects 18% of food surplus times local authority. Here the paper supplies productive potential and no comparable population or subsistence series. Use the paper's current productive potential as a proxy for the taxable base and multiply by 0.18 and cell authority. This omits the regional model's subsistence deduction and has different units. A uniform 18% factor cancels in the paper's relative strength ratios, while spatial differences in authority can change those ratios.

Initialize authority at 1. Each cell transferred in war resets to 0.25. At each subsequent five year step, authority approaches 1 as 1 - (1 - authority) exp(-5/40), following the regional conquest rule. Secession and disconnected splits carry cell authority because this arm models conquest friction only. No local autonomy or tribute/trade classification is inferred from the paper's cells. A separate arm would require a defensible mapping of local communities and partner relationships.

Use collectible potential for nation totals and all connected resource sums in conflict estimation. Keep target productive potential in expected gains. Preserve the source and disable the fiscal hooks entirely for the baseline. Compare short traces and record authority and budget invariants before any full history.

Recovery occurs before the next period's war, after the preceding period's conquest reset. The regional engine updates authority at the end of its step. The first step here starts at full authority. Fiscal receipts are an index of productive potential, not monetary revenue. The existing relative allocation and conflict formulas still determine outcomes, so this change does not impose a separate expenditure ceiling or accumulate a treasury.

The same seed initializes both arms. Random draws can diverge when political paths diverge, so this is a matched seed comparison without guaranteed identical future shocks.

The three-period baseline switch matched original returned results, final territories, origin attributes and RNG state exactly. The fiscal short run passed authority, total receipts and connected and unconnected resource checks. Its final authority and audit are saved separately in fiscal-state.rds. Numeric helper checks cover reset, eight recovery steps and receipt arithmetic.
