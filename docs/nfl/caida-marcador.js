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

function render(){const v=document.querySelector('input[name="cm-view"]:checked').value;
 const cfg={bucket:[DATA.by_bucket,"landing_resid",x=>sg(x)+" yd"],
  late:[DATA.bucket_x_late,"final_resid",x=>sg(x)+" yd"],
  origin:[DATA.bucket_x_origin,"final_resid",x=>sg(x)+" yd"],
  gaps:[DATA.gaps_vs_tie,"final_resid_gap",x=>sg(x)+" yd"]}[v];
 bars("#cm-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>("n="+num(r.n)+(r.gross_mean?" · gross "+r.gross_mean.toFixed(1):"")+(r.touchback_resid_pp!=null?" · TB resid. "+sg(r.touchback_resid_pp)+" pp":"")+(r.final_resid!=null&&v==="bucket"?" · final resid. "+sg(r.final_resid):"")));
 document.querySelector("#cm-view-note").textContent={
  bucket:"Caída residual por marcador: -0.34 a +0.58 yd; el final se mueve más que la caída.",
  late:"Final residual por marcador y tramo: perdiendo 15+ en Q4, -2.24 yd.",
  origin:"Final residual por marcador y origen corto (pin) o largo (bombazo).",
  gaps:"Brecha de final residual contra empate: perdiendo 15+ -2.23 yd."}[v];}
function renderTable(rows){document.querySelector("#cm-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${r.gross_mean.toFixed(1)}</td><td class="num">${sg(r.landing_resid)}</td><td class="num">${sg(r.touchback_resid_pp)}</td><td class="num">${sg(r.final_resid)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_score_state.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cm-view-table",DATA.by_bucket,renderTable,"final_resid");
 document.querySelectorAll('input[name="cm-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cm-view-note").textContent="No se pudieron cargar los datos.";});
