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
const num=v=>v.toLocaleString("es");
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);

let DATA=null;
function render(){const v=document.querySelector('input[name="pd-view"]:checked').value;
 if(v==="banda"){bars("#pd-bars",DATA.by_band,"gmxg_per100",x=>sgn(x),r=>r.group,r=>"n="+num(r.n)+" · goles="+r.goals+" · xG/tiro "+r.xg_per_shot.toFixed(3));}
 else if(v==="tecnica"){bars("#pd-bars",DATA.by_technique,"gmxg_per100",x=>sgn(x),r=>r.group,r=>"n="+num(r.n)+" · xG/tiro "+r.xg_per_shot.toFixed(3)+" · 1er toque "+pct(r.first_time_pct));}
 else if(v==="conv"){bars("#pd-bars",DATA.by_group,"conv_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · goles="+r.goals+" · xG/tiro "+r.xg_per_shot.toFixed(3));}
 else{bars("#pd-bars",DATA.by_group,"xg_per_shot",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · cuota "+pct(r.share)+" · goles-xG/100 "+sgn(r.gmxg_per100));}
 document.querySelector("#pd-view-note").textContent=v==="banda"?"Débil xG<.05: 0/87 goles, −3.22/100; débil .10–.20: +10.04/100 (39 tiros).":v==="tecnica"?"Normal débil +3.47/100; media volea débil −3.30/100.":v==="conv"?"Conversión: débil 11.9%, dominante 9.6%, cabeza/otro 11.7%.":"xG/tiro: débil 0.101, dominante 0.084, cabeza/otro 0.121.";}
function renderTable(rows){document.querySelector("#pd-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player} <span class="bar-team">${r.team} · ${r.dominant_foot}</span></td><td class="num">${r.foot_shots}</td>
 <td class="num">${pct(r.weak_share)}</td><td class="num">${r.weak_goals}</td>
 <td class="num">${r.weak_xg.toFixed(2)}</td><td class="num">${sgn(r.goals_minus_xg)}</td></tr>`).join("");}
fetch("../data/wc2022_weak_foot.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pd-table",d.players,renderTable,"weak_share");
 document.querySelectorAll('input[name="pd-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pd-view-note").textContent="No se pudieron cargar los datos.";});
