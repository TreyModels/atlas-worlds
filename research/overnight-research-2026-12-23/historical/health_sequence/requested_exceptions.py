"""Distinct observed trajectory exceptions, not regression refits."""
import json,collections
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent;src=(p/'four_stage.py').read_text().split('for d,m,f,s in itertools.product')[0];env={'__file__':str(p/'four_stage.py')};exec(compile(src,'four_stage_prefix','exec'),env);eligible=env['eligible'];cross=env['cross'];out=[]
for c,rows in eligible.items():
 a=np.array(rows,float);year=a[:,0].astype(int);dtp,mort,fert,school=a[:,1],a[:,2],a[:,3],a[:,4];sc=cross(year,school,50,'up');mc=cross(year,mort,50,'down');school_before_mortality=(sc['status']=='observed' and mc['status']=='observed' and sc['upper_year']<=mc['lower_year'])
 # At least 5 years with mortality <=50 and TFR>4 at every common observed point.
 spells=[];start=None
 for i,ok in enumerate((mort<=50)&(fert>4)):
  if ok and start is None:start=i
  if start is not None and (not ok or i==len(year)-1):
   end=i if ok and i==len(year)-1 else i-1
   if end>start and year[end]-year[start]>=5:spells.append((int(year[start]),int(year[end]),int(end-start+1)))
   start=None
 # At least 10 calendar years/6 shared observations, TFR drops >=1, while entire observed GER range <=5 percentage points.
 windows=[]
 for i in range(len(year)):
  for j in range(i+5,len(year)):
   if year[j]-year[i]>=10 and fert[i]-fert[j]>=1 and np.ptp(school[i:j+1])<=5:
    windows.append({'start':int(year[i]),'end':int(year[j]),'common_n':int(j-i+1),'fertility_start':float(fert[i]),'fertility_end':float(fert[j]),'GER_min':float(np.min(school[i:j+1])),'GER_max':float(np.max(school[i:j+1]))})
 best=max(windows,key=lambda z:(z['end']-z['start'],z['common_n'])) if windows else None
 # GER growth >=10 points while U5MR falls <5% over >=10y, then later U5MR falls >=10% over >=10y; 6 common obs per phase.
 stages=[]
 for i in range(len(year)):
  for j in range(i+5,len(year)):
   if year[j]-year[i]<10 or school[j]-school[i]<10 or mort[j]<.95*mort[i]:continue
   for k in range(j+5,len(year)):
    if year[k]-year[j]>=10 and mort[k]<=.9*mort[j]:
     stages.append({'start':int(year[i]),'middle':int(year[j]),'end':int(year[k]),'GER_start':float(school[i]),'GER_middle':float(school[j]),'u5_start':float(mort[i]),'u5_middle':float(mort[j]),'u5_end':float(mort[k]),'phase1_n':j-i+1,'phase2_n':k-j+1});break
 phase=min(stages,key=lambda z:(z['start'],z['middle'],z['end'])) if stages else None
 if school_before_mortality or spells or best or phase:out.append({'country':c,'school_expansion_then_mortality_decline':phase,'common_n':len(year),'common_start':int(year[0]),'common_end':int(year[-1]),'school50_before_mortality50':school_before_mortality,'school_crossing':sc,'mortality_crossing':mc,'mortality_le50_TFR_gt4_spells':spells,'fertility_drop_ge1_GER_range_le5':best})
obj={'method':'179 countries with >=10 shared annual observations spanning >=10 years for DTP3, U5MR, TFR and secondary GER. Category A requires nonoverlapping observed secondary GER50 before mortality50 threshold intervals. Category B: at least five years with U5MR<=50 and TFR>4 at every observed common point. Category C: >=10 years, >=6 common observations, TFR declines >=1 birth/woman and within-window GER range <=5 percentage points; choose longest qualifying window. Threshold and temporal window rules exploratory.','caveats':'Category A concerns crossing 50, not whether school expansion began before mortality decline. B thresholds arbitrary; C concerns GER stability, not all schooling or female attainment. Source series modeled/survey and mixed vintages, intervals have gaps, many countries censored. No causal explanations or population rate; duration means first-to-last qualifying observation, not continuous daily adherence.','phase_test':'GER rises >=10 points over >=10y with U5MR falling less than 5%, followed by >=10y with U5MR declining >=10%; >=6 common observations per phase. Earliest qualifying window selected retrospectively. This identifies local windows, not the onset of either process.','results':out};(p/'requested_exceptions.json').write_text(json.dumps(obj,indent=2)+'\n');print('eligible',len(eligible),'any',len(out),'A',sum(x['school50_before_mortality50'] for x in out),'B',sum(bool(x['mortality_le50_TFR_gt4_spells']) for x in out),'C',sum(bool(x['fertility_drop_ge1_GER_range_le5']) for x in out),'phase',sum(bool(x['school_expansion_then_mortality_decline']) for x in out));
for kind in ('school_expansion_then_mortality_decline','school50_before_mortality50','mortality_le50_TFR_gt4_spells','fertility_drop_ge1_GER_range_le5'):
 print(kind,[(x['country'],x[kind]) for x in out if x[kind]][:15])
