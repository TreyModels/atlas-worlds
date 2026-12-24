import json,csv,urllib.request,pathlib,datetime
p=pathlib.Path(__file__).parent
codes={'density':'EN.POP.DNST','dependency':'SP.POP.DPND','age_0_14_pct':'SP.POP.0014.TO.ZS','age_65plus_pct':'SP.POP.65UP.TO.ZS','income_bottom20':'SI.DST.FRST.20','income_second20':'SI.DST.02ND.20','income_middle20':'SI.DST.03RD.20','income_fourth20':'SI.DST.04TH.20','income_top20':'SI.DST.05TH.20','aid_pct_gni':'DT.ODA.ODAT.GN.ZS','debt_pct_gni':'DT.DOD.DECT.GN.ZS','education_spend_pct_gdp':'SE.XPD.TOTL.GD.ZS','education_spend_pct_gov':'SE.XPD.TOTL.GB.ZS','female_primary_ger':'SE.PRM.ENRR.FE','female_secondary_ger':'SE.SEC.ENRR.FE','female_tertiary_ger':'SE.TER.ENRR.FE','female_lfp':'SL.TLF.CACT.FE.ZS','primary_pupil_teacher':'SE.PRM.ENRL.TC.ZS','basic_water':'SH.H2O.BASW.ZS','basic_sanitation':'SH.STA.BASS.ZS','dtp_immunization':'SH.IMM.IDPT','measles_immunization':'SH.IMM.MEAS','child_stunting':'SH.STA.STNT.ZS','health_spending_pct_gdp':'SH.XPD.CHEX.GD.ZS'}
rows=[]; meta={}
for name,code in codes.items():
 url=f'https://api.worldbank.org/v2/country/all/indicator/{code}?format=json&per_page=20000&date=1900:2025'
 try:
  with urllib.request.urlopen(url,timeout=25) as f: data=json.load(f)
  if len(data)<2 or not isinstance(data[1],list): raise ValueError(str(data)[:200])
  (p/(name+'.json')).write_text(json.dumps(data))
  current=[(x['countryiso3code'],x['date'],name,x['value']) for x in data[1] if x.get('value') is not None and len(x.get('countryiso3code',''))==3]
  rows.extend(current); meta[name]={'indicator':code,'url':url,'rows':len(current),'status':'includes aggregates; model/observation provenance requires series metadata'}
 except Exception as e: meta[name]={'indicator':code,'url':url,'error':str(e)}
with (p/'panel_long.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['iso3','year','indicator','value']);w.writerows(rows)
coverage={}
for iso,year,name,v in rows:
 k=(name,int(year)//5*5);coverage[k]=coverage.get(k,0)+1
with (p/'coverage_5year.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['indicator','five_year_start','nonmissing_country_year_rows_including_aggregates']);w.writerows((*k,v) for k,v in sorted(coverage.items()))
(p/'manifest.json').write_text(json.dumps({'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'series':meta},indent=2))
print(json.dumps(meta,indent=2))
