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
function render(){const v=document.querySelector('input[name="dr-view"]:checked').value;
 if(v==="quintiles"){bars("#dr-bars",DATA.quintiles,"dr_next",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · DR t "+r.dr_t.toFixed(3)+" · victorias t+1 "+pct(r.win_pct_next));}
 else if(v==="superficie"){bars("#dr-bars",DATA.by_surface,"serve_won_pct",x=>pct(x),r=>r.group,r=>"puntos saque ganados · resto "+pct(r.return_won_pct)+" · DR liga 1.000 por construcción");}
 else if(v==="reciente"){bars("#dr-bars",DATA.recent.slice(0,15),"dominance_ratio",x=>x.toFixed(3),r=>r.player,r=>num(r.matches)+" partidos · saque "+pct(r.serve_won_pct)+" · resto "+pct(r.return_won_pct));}
 else{bars("#dr-bars",DATA.players.slice(0,15),"dominance_ratio",x=>x.toFixed(3),r=>r.player,r=>num(r.matches)+" partidos · saque "+pct(r.serve_won_pct)+" · resto "+pct(r.return_won_pct));}
 document.querySelector("#dr-view-note").textContent=v==="quintiles"?"Q5 DR 1.194 → 1.176 y 69.5% victorias al año siguiente; Q1 0.929 → 0.959 y 44.6%.":v==="superficie"?"Hierba: saque 65.9% y resto 34.1%. Arcilla: 61.9% y 38.1%. El DR de liga es 1.000 por construcción.":v==="reciente"?"2024-2026: Sinner DR 1.482, Alcaraz 1.302, Djokovic 1.299.":"2016-2026, 100+ partidos: Federer 1.349, Djokovic 1.338, Nadal 1.313.";}
function renderTable(rows){document.querySelector("#dr-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${r.matches}</td><td class="num">${r.dominance_ratio.toFixed(3)}</td><td class="num">${pct(r.serve_won_pct)}</td><td class="num">${pct(r.return_won_pct)}</td><td class="num">${pct(r.win_pct)}</td></tr>`).join("");}
fetch("../data/atp_dominance_ratio.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#dr-table",DATA.players,renderTable,"dominance_ratio");
 document.querySelectorAll('input[name="dr-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#dr-view-note").textContent="No se pudieron cargar los datos.";});
