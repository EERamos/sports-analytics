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
let DATA=null;
function render(){const v=document.querySelector('input[name="xb-view"]:checked').value;
 if(v==="angulo"){bars("#xb-bars",DATA.by_angle_hard,"xbh_rate",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · HR "+pct(r.hr_rate));}
 else if(v==="persistencia"){const p=DATA.meta.persistence;const rows=[{group:"EV media",r:p.ev_r},{group:"Cuota hard-hit",r:p.hard_hit_r},{group:"HR%",r:p.hr_r},{group:"XBH% total",r:p.xbh_r},{group:"XBH% en 95+",r:p.xbh_hard_r},{group:"XBH% en <95",r:p.xbh_soft_r}];
  bars("#xb-bars",rows,"r",x=>"r="+x.toFixed(3),r=>r.group,r=>"split-half por bateador");}
 else{bars("#xb-bars",DATA.bands,"xbh_rate",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · HR "+pct(r.hr_rate)+" · xwOBA "+r.xwoba.toFixed(3));}
 document.querySelector("#xb-view-note").textContent=v==="angulo"?"A 95+ mph y 25-35 grados: XBH 57.6%. A 95+ y <10 grados: 4.4%.":v==="persistencia"?"El proceso persiste (EV r=0.782) mas que el resultado (XBH% r=0.458; dentro de banda, 0.283).":"XBH por BIP: 1.83% bajo 80 mph a 47.12% a 110+. El salto esta en 95.";}
function renderTable(rows){document.querySelector("#xb-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${num(r.n)}</td><td class="num">${pct(r.xbh_rate)}</td><td class="num">${pct(r.hr_rate)}</td><td class="num">${r.ev.toFixed(1)}</td><td class="num">${pct(r.xbh_hard_rate)}</td></tr>`).join("");}
fetch("../data/mlb_xbh_ev.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#xb-table",DATA.batters,renderTable,"xbh_rate");
 document.querySelectorAll('input[name="xb-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#xb-view-note").textContent="No se pudieron cargar los datos.";});
