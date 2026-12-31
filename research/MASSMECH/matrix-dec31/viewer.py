import pandas as pd
import json,base64,gzip
from pathlib import Path
d=pd.read_csv('matrix.csv.gz')
fields='design scope exposure outcome unit rule treated controls events comparisons pre_gap post_gap did lo hi p q holm'.split()
payload=base64.b64encode(gzip.compress(d[fields].to_json(orient='values',double_precision=7).encode())).decode()
html=r"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>MASSMECH · Schooling and development</title>
<style>
body{font:16px system-ui;color:#172f37;margin:3vw;background:#faf9f4}h1{font:36px Georgia;margin-bottom:8px}p{max-width:90ch;line-height:1.6}label{display:inline-grid;gap:5px;font-size:14px;margin:8px 8px 12px 0}select,input,button{padding:9px;border:1px solid #b8c1bf;background:white;color:inherit;font:inherit;border-radius:5px}button{cursor:pointer}#pane{overflow:auto;max-height:60vh}table{font-size:14px;border-collapse:collapse;white-space:nowrap;width:100%;font-variant-numeric:tabular-nums}td,th{text-align:right;padding:9px;border-bottom:1px solid #ddd}td:nth-child(-n+2),th:nth-child(-n+2){text-align:left}th{position:sticky;top:0;background:#163d48;color:white}tr:hover{background:#e1ede9}.positive{color:#00664f}.negative{color:#a43924}small{color:#4b575a}#status{margin:14px 0}</style>
<h1>Schooling and development</h1>
<p>Each row compares the change in an outcome between two groups of countries in the same years. The difference in the group gaps is the DiD. These comparisons describe associations. Use earlier and later changes to check timing. The samples can differ.</p>
<label>Period<select id="period"><option value="concurrent">During the exposure</option><option value="growth">Later growth minus earlier growth</option><option value="prior">Three years before</option><option value="later">Three years after</option></select></label>
<label>Sample<select id="sample"><option value="all">All systems</option><option value="LMIC">Low and middle income</option><option value="low">Low income</option><option value="region">Same region and year</option></select></label>
<label>Exposure<select id="x"></select></label><label>Outcome<select id="y"></select></label>
<label>Minimum countries per arm<input type="number" id="min" value="5" min="5" max="200" style="width:80px"></label>
<button id="reverse">Reverse direction</button> <button id="save">Save filtered CSV</button>
<div id="status">Loading estimates…</div><div id="pane"><table><thead><tr><th>Exposure</th><th>Outcome</th><th>Unit</th><th>Countries A / B</th><th>Earlier gap</th><th>Later gap</th><th>DiD</th><th>95% interval</th><th>BH q</th><th>Holm p</th></tr></thead><tbody></tbody></table></div>
<p><small>Log points equal 100 times the natural log change. A percentage point is a change in a rate. The growth view compares the three years before the exposure with the three years after it. The other views compare levels. Hover over a row for the group rule and number of periods. Intervals are approximate and pointwise. Small samples and repeated country histories limit precision.</small></p>
<script>
const $=id=>document.getElementById(id), fmt=v=>v==null?'–':v.toFixed(2), prob=v=>v==null?'–':v<.001?'<.001':v.toFixed(3);
let data,filtered;
function draw(){
 filtered=data.filter(r=>r[0]==$('period').value&&r[1]==$('sample').value&&(!$('x').value||r[2]==$('x').value)&&(!$('y').value||r[3]==$('y').value)&&Math.min(r[6],r[7])>=+$('min').value);
 $('status').textContent=filtered.length.toLocaleString()+' comparisons · showing up to 500. Choose an exposure or outcome to narrow the list.';
 const body=document.querySelector('tbody');body.replaceChildren();
 for(const a of filtered.slice(0,500)){
 const tr=body.insertRow();tr.title=a[5]+' · '+a[8]+' exposed periods and '+a[9]+' comparison periods';
 [a[2].replaceAll('_',' '),a[3].replaceAll('_',' '),a[4],a[6]+' / '+a[7],fmt(a[10]),fmt(a[11]),fmt(a[12]),fmt(a[13])+' to '+fmt(a[14]),prob(a[16]),prob(a[17])].forEach((text,j)=>{const td=tr.insertCell();td.textContent=text;if(j==6)td.className=a[12]>0?'positive':'negative'});
 }}
async function init(){
 const bytes=Uint8Array.from(atob('PAYLOAD'),c=>c.charCodeAt(0));
 data=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json();
 for(const [id,i] of [['x',2],['y',3]]){
 $(id).add(new Option('All',''));
 for(const v of [...new Set(data.map(r=>r[i]))].sort())$(id).add(new Option(v.replaceAll('_',' '),v));
 }
 $('x').value='upper_completion_3';
 for(const f of document.querySelectorAll('select,input'))f.onchange=draw;
 $('reverse').onclick=()=>{const a=$('x').value,b=$('y').value;$('x').value=b;$('y').value=a.replace(/_(3|5|large|20)$/,'');draw()};
 $('save').onclick=()=>{const rows=[FIELDS,...filtered];const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([rows.map(r=>r.map(x=>JSON.stringify(x??'')).join(',')).join('\n')],{type:'text/csv'}));a.download='massmech.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)};
 draw();
}
init().catch(e=>$('status').textContent='Open this file in a current browser with gzip support. '+e);
</script></html>"""
Path('matrix.html').write_text(html.replace('FIELDS',json.dumps(fields)).replace('PAYLOAD',payload))
