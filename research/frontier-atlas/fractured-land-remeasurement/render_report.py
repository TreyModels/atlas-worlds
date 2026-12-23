"""Generate a factual status/report from completed fixed-design histories."""
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parent


def table(frame, columns):
    labels=[label for _,label in columns]
    rows=['| '+' | '.join(labels)+' |','| '+' | '.join(['---']*len(labels))+' |']
    for record in frame.to_dict('records'):
        vals=[]
        for key,_ in columns:
            value=record[key]
            vals.append('—' if pd.isna(value) else f'{value:.3f}' if isinstance(value,float) and not value.is_integer() else str(int(value)) if isinstance(value,(int,float)) else str(value))
        rows.append('| '+' | '.join(vals)+' |')
    return '\n'.join(rows)


def render(status):
    n,target=status['completed'],status['target']
    text=f'''# Measuring Fractured-Land histories

**{n} of {target} planned preferred-specification histories complete.** Updated {status['updated_utc']}.

This report updates after each complete 500-period history. Each history spans 2,500 elapsed years, with one five-year observation per period. Pending and partial histories do not enter the tables. The planned seeds are 1001–1030; a small completed subset is a progress report, not the thirty-history ensemble.

The simulation uses the recovered December 2022 replication R transitions with the authors' preferred parameters and full-world inputs. Observation hooks add persistent labels and regional ownership logs without entering transition decisions. A paired three-period replay matched every original returned field, final territories, origin attributes and the RNG state exactly. Every ordered land-neighbor list also matches the unchanged historical spdep C kernel and an independent implementation. This establishes implementation checks, not exact reproduction of the publication's unreported random seeds.

Source access is qualified: Harvard downloads were unavailable. The pinned public mirror matches all fifteen recovered files' official catalog byte sizes and its Git blob identities, but official content checksums were unavailable. The author-linked August 2022 source was separately recovered and differs from this later version. [Source provenance](source/PROVENANCE.json), [version comparison](mirror-discovery/author-aug2022/PROVENANCE.json), [declared design](PLAN.md).

The authors' China mask contains 1,415 cells and Europe 1,285. At 2,036.89 nominal km² per full hexagon, the reporting regions cover 2.882 and 2.617 million km² respectively. These are the authors' masks, not our earlier windows, and the areas are full model cells rather than coastline-clipped land. One million km² is therefore about 34.7% of the China mask and 38.2% of the Europe mask. Model ownership does not separately measure fiscal integration or hegemony.

'''
    text+='**Batch state:** '+status.get('state','unknown')+'. '+status.get('reason','')+'\n\n'
    if n:
        series=pd.read_csv(ROOT/'measurement/regional-series.csv')
        series=series[series.id_convention=='strict']
        last=series[series.elapsed_year==2500]
        concentration=last.groupby('region').agg(histories=('seed','size'),mean_endpoint_HHI=('HHI','mean'),median_endpoint_largest_km2=('largest_km2','median')).reset_index()
        text+='## The published concentration reading\n\n'+table(concentration,[('region','Region'),('histories','Histories'),('mean_endpoint_HHI','Mean endpoint HHI'),('median_endpoint_largest_km2','Median endpoint leading-state km²')])+'\n\n'
        rec=pd.read_csv(ROOT/'measurement/recurrence-summary.csv')
        selected=rec[(rec.id_convention=='strict')&(rec.threshold_km2==1000000)&(rec.exit_ratio.isin([.8,1.]))]
        selected=selected[((selected.duration==50)&(selected.exit_ratio==.8))|((selected.duration==0)&(selected.exit_ratio==1.))]
        text+='## Regional large-state presence\n\n'+table(selected,[('region','Region'),('duration','Entry duration, years'),('exit_ratio','Exit / entry threshold'),('histories','Histories'),('formed','Reached scale'),('histories_with_loss','Histories with loss'),('histories_with_return','Histories with return')])+'\n\n'
        text+='Entry is at one million nominal km². The durable definition requires 50 elapsed years above that threshold and loss below 800,000 km². The immediate definition reproduces our earlier threshold convention, with loss below one million km². These are continuous regional-presence spells; the leading government can change. Multiple losses within a history do not create independent histories. [All thresholds and events](measurement/recurrence-summary.csv).\n\n'
        footprint=pd.read_csv(ROOT/'measurement/footprint-summary.csv')
        text+='## Recovery of the former footprint\n\n'+table(footprint,[('region','Region'),('id_convention','Split identity convention'),('histories','Histories'),('anchors','Qualified anchors'),('eligible_fragmentation_losses','Fragmentation losses'),('observed_recoveries','Durable recoveries'),('original_id_recoveries','Anchor ID'),('other_id_recoveries','Other ID'),('censored_losses','Unreturned at end')])+'\n\n'
        text+='The anchor is the first single government to remain above one million km² for 50 years. Its in-region territory at confirmation is frozen. Fragmentation means no government holds 80% of that territory; recovery requires one ID to hold at least 80% for 50 years. Direct replacement without fragmentation is separately recorded as displacement. Strict IDs terminate a disconnected parent; the sensitivity convention lets its largest component retain the label. Both conventions describe identical territorial partitions. An “other ID” is not automatically a genealogical successor, and an ID is an operational observation rule rather than a reconstructed dynasty.\n\n'
        text+='A loss near the end has less opportunity to recover. The event tables retain available follow-up and censoring, so an unreturned loss is not evidence of permanent failure. These histories cannot establish historical recovery probabilities, and their different masks and 2,500-year horizon preclude a direct comparison of counts with our earlier 2,000-year batches. [Individual footprint outcomes](measurement/footprint-runs.csv), [regional events](measurement/recurrence-losses.csv).\n\n'
    else:
        text+='No complete substantive history is available yet. The three-period instrumentation replay is a software check and is excluded from recurrence and footprint estimates.\n\n'
    text+='The baseline reference is Fernández-Villaverde, Koyama, Lin and Sng (2023), *The Fractured-Land Hypothesis*, *Quarterly Journal of Economics* 138(2):1173–1231, [doi:10.1093/qje/qjad003](https://doi.org/10.1093/qje/qjad003). This exercise changes observation and outcome definitions while preserving the recovered model transitions. It adds no institutional mechanism or forced-collapse intervention.\n'
    tmp=ROOT/'REPORT.tmp'
    tmp.write_text(text)
    tmp.replace(ROOT/'REPORT.md')
