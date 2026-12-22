# One-time gains from territorial transfers

Run from the project root with the dependencies in `hydraulic/requirements.txt`.

```sh
python hydraulic/spoils_experiment.py --region china
python hydraulic/spoils_experiment.py --region europe
```

The experiment takes the strong, contingent-legitimacy arm from [LEGITIMACY.md](LEGITIMACY.md). It uses the same 32 paired seeds, seven initial states, 2,000 synthetic years, terrain, reinvestment, relief and crisis rules. Both northern concentration and distributed frontier pressure are run on both maps. Four arms switch the treasury transfer and district output loss on and off independently.

## Accounting

- **Treasury transfer.** When an existing polity gains a district, it can receive 65% of the defeated polity's positive cash balance weighted by the fraction of its tax potential that changed hands. The same amount leaves the defeated treasury. Negative reserves yield no payout. Captured cash enters ordinary treasury reserves and can support the next fiscal period; the model creates no new wealth from conquest.
- **Damage.** A conquered district's next fiscal year's production is reduced by an additional 20 percentage points, capped at 45% across overlapping episodes. The impairment shrinks by 18% of its remaining value each year. The population does not mechanically shrink as part of this disturbance. The coefficients are exploratory.
- **Slow integration.** New territory still takes time to produce recurring taxes, independently of either switch. A treasury transfer does not count as a recurring tax receipt.
- A breakaway does not trigger the transfer or damage rules. The experiment captures a fiscal consequence of conquest; it does not model deliberate selection of a contest in anticipation of the payout, and it represents neither private wealth inventories nor private distributions of spoils.

The endpoint file records each draw's cumulative captured cash, number of transfers with positive cash, and district output loss. Cumulative cash is gross turnover in synthetic treasury units and can include the same resources changing hands more than once. District output loss is the sum of modeled percentage-point losses across districts and years rather than money. Results describe matched synthetic scenarios and are not historical estimates.

Run `python hydraulic/spoils_summary.py` to check the matched seed sets and verify that the neither-switch control reproduces the previous legitimacy output. It writes the paired contrasts.
