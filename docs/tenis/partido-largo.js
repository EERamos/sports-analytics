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

function render(){const v=document.querySelector('input[name="pl-view"]:checked').value;
 if(v==="diferencia"){bars("#pl-bars",DATA.by_prev_diff,"residual_pp",x=>x.toFixed(2)+" pp",r=>r.group,r=>"n="+num(r.n)+" · gana "+pct(r.win_pct));}
 else if(v==="superficie"){bars("#pl-bars",DATA.by_surface,"min_per_game",x=>x.toFixed(2),r=>r.group,r=>"n="+num(r.n)+" · "+r.sec_per_point+" s/punto · mediana "+r.minutes_median+" min");}
 else if(v==="nivel"){bars("#pl-bars",DATA.by_level,"sec_per_point",x=>x.toFixed(1)+" s",r=>r.group,r=>"n="+num(r.n)+" · "+r.min_per_game+" min/juego · mediana "+r.minutes_median+" min");}
 else{bars("#pl-bars",DATA.by_prev_minutes,"residual_pp",x=>x.toFixed(2)+" pp",r=>r.group,r=>"n="+num(r.n)+" · gana "+pct(r.win_pct)+" vs "+pct(r.expected_pct)+" Elo");}
 document.querySelector("#pl-view-note").textContent=v==="diferencia"?"60+ min más que el rival: -4.69 pp. 60+ menos: +5.51 pp. El diferencial manda.":v==="superficie"?"Arcilla 4.59 min/juego; hierba 4.09 pero mediana más larga por juegos acumulados.":v==="nivel"?"Grand Slam tarda por formato Bo5, no por ritmo: 42.7 s/punto, como el resto.":"Previo de 180+ min: -3.42 pp contra Elo en la ronda siguiente; <90 min: +2.64 pp.";}
function renderTable(rows){document.querySelector("#pl-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${pct(r.win_pct)}</td><td class="num">${pct(r.expected_pct)}</td><td class="num">${r.residual_pp.toFixed(2)}</td></tr>`).join("");}
fetch("../data/atp_long_match_next_round.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pl-table",DATA.by_prev_diff,renderTable,"residual_pp");
 document.querySelectorAll('input[name="pl-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pl-view-note").textContent="No se pudieron cargar los datos.";});
