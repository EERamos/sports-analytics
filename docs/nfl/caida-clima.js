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
let DATA=null;

function render(){const v=document.querySelector('input[name="cc-view"]:checked').value;
 const cfg={roof:[DATA.by_roof,"landing_resid",x=>(x>0?"+":"")+x.toFixed(2)+" yd"],
  wind:[DATA.by_wind,"touchback_resid_pp",x=>(x>0?"+":"")+x.toFixed(2)+" pp"],
  temp:[DATA.by_temp,"landing_resid",x=>(x>0?"+":"")+x.toFixed(2)+" yd"],
  cross:[DATA.roof_x_origin,"final_resid",x=>(x>0?"+":"")+x.toFixed(2)+" yd"]}[v];
 bars("#cc-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>"n="+num(r.n)+" · gross "+r.gross_mean.toFixed(1)+" · final resid. "+(r.final_resid>0?"+":"")+r.final_resid.toFixed(2));
 document.querySelector("#cc-view-note").textContent={
  roof:"Techo cerrado caída residual −0.25 yd y final −1.47; aire libre final +0.59.",
  wind:"Viento 16+ mph: touchback residual +2.75 pp; gross apenas cambia.",
  temp:"Frío <40 °F: caída residual +1.91 yd; 80+ °F: −0.77. Gradiente monótono.",
  cross:"Pin (origen ≤50) bajo techo cerrado: inside-10 residual +5.46 pp (n=206)."}[v];}
function renderTable(rows){document.querySelector("#cc-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${r.gross_mean.toFixed(1)}</td><td class="num">${fx(r.landing_resid,2)}</td><td class="num">${fx(r.final_resid,2)}</td><td class="num">${pct(r.touchback_pct,1)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_weather_roof.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cc-view-table",DATA.by_roof,renderTable,"n");
 document.querySelectorAll('input[name="cc-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cc-view-note").textContent="No se pudieron cargar los datos.";});
