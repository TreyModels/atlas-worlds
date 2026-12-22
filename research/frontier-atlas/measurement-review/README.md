# Historical measurement and chronology

Start with [the four-case chronology and recalculated results](CHRONOLOGY.md). It contains the historical findings, the Roman reference's geographic scope, and the limits of interpreting saved model areas as hegemony. The [codebook](CODEBOOK.md) states the same rules for all cases.

* [Initial measurement audit](MEASUREMENT.md)
* [39 dated event records](chronology.csv)
* [34 source records and access limits](chronology-sources.csv)
* [Historical transition chart](figures/historical-transitions.png)
* [Scale sensitivity chart](figures/scale-sensitivity.png)
* [All threshold summaries](recalculated/summary.csv)
* [Same-label duration checks](recalculated/same-label-spells.csv)
* [Reference scope and input hashes](recalculated/reference.json)

No new simulations were run. The original checkpoint and prior experiment outputs remain unchanged. Replay the read-only recalculation, validate its outputs, and redraw the figures from the repository root:

```bash
python3 research/frontier-atlas/measurement-review/recalculate.py
python3 research/frontier-atlas/measurement-review/validate_recalculation.py
python3 research/frontier-atlas/measurement-review/figures.py
```

The archived inputs are sufficient. A new download of raw Cliopatria was attempted but timed out; it contributed no new geometry or area estimates. The recalculation uses the exact previously archived Rome-in-Europe reference rather than an unverified whole-Rome area. Historical chronology is checked against the linked sources, not inferred from simulation trajectories.
