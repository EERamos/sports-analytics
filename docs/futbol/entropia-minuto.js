"use strict";
function bars(el,rows,key,fmt,nameFn,subFn){const vals=rows.map(r=>r[key]).filter(v=>v!=null);
 const lo=Math.min(0,...vals),hi=Math.max(0,...vals),span=hi-lo||1;
 document.querySelector(el).innerHTML=rows.map(r=>{const v=r[key];
  const left=((Math.min(0,v)-lo)/span)*100,width=(Math.abs(v)/span)*100;
  return `<div class="bar-row"><span class="bar-name">${nameFn(r)}<span class="bar-team">${subFn(r)}</span></span>
  <span class="bar-track"><span class="bar-fill${v<0?" neg":""}" style="left:${left}%;width:${width}%"></span>
  ${lo<0?`<span class="bar-zero" style="left:${((0-lo)/span)*100}%"></span>`:""}</span>
  <span class="bar-val">${fmt(v)}</span></div>`;}).join("");}
function sortable(tableSel,rows,render,defaultKey){let key=defaultKey,dir=-1;
 const draw=()=>render(rows.slice().sort((a,b)=>dir*(((a[key]??-Infinity))-((b[key]??-Infinity)))));
 document.querySelectorAll(tableSel+" th.sortable").forEach(th=>{th.addEventListener("click",()=>{
  if(key===th.dataset.key)dir*=-1;else{key=th.dataset.key;dir=-1;}draw();});});draw();}
const pct=(v,d=1)=>(100*v).toFixed(d)+"%";
const num=v=>Math.round(v).toLocaleString("es");
const fx=(v,d=3)=>v==null?"—":v.toFixed(d);
const sg=(v,d=2)=>(v>0?"+":"")+v.toFixed(d);
let DATA=null;

function render(){const v=document.querySelector('input[name="em-view"]:checked').value;
 const cfg={band:[DATA.by_band,"joint_entropy_bits",x=>x.toFixed(3)],
  period:[DATA.by_period,"joint_entropy_bits",x=>x.toFixed(3)],
  teams:[DATA.teams,"entropy_gap_bits",x=>sg(x,3)],
  corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#em-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="corr"?("n="+r.groups+" grupos")
   :v==="teams"?("temprano "+r.entropy_early.toFixed(3)+" · tarde "+r.entropy_late.toFixed(3)+" · acierto "+sg(r.complete_gap_pp,1)+" pp")
   :("pases "+num(r.passes)+" · condicional "+r.cond_entropy_bits.toFixed(3)+" · acierto "+pct(r.complete_pct,1)));
 document.querySelector("#em-view-note").textContent={
  band:"90+ reg. 5.322 bits; 15–29 mínima reglamentaria 5.206; prórroga 2 5.159.",
  period:"2ª parte 5.270 bits contra 1ª 5.236; prórroga por debajo del arranque.",
  teams:"España abre tarde +0.206 bits; México cierra −0.189.",
  corr:"Banda contra entropía r=0.865 entre 7 bandas reglamentarias."}[v];}
function renderTable(rows){document.querySelector("#em-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.band}</td><td class="num">${num(r.passes)}</td><td class="num">${fx(r.joint_entropy_bits)}</td><td class="num">${fx(r.cond_entropy_bits)}</td><td class="num">${sg(r.excess_vs_first_bits,3)}</td><td class="num">${pct(r.complete_pct,1)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_entropy_minute_band.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#em-view-table",DATA.by_band,renderTable,"joint_entropy_bits");
 document.querySelectorAll('input[name="em-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#em-view-note").textContent="No se pudieron cargar los datos.";});
