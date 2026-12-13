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

function render(){const v=document.querySelector('input[name="zz-view"]:checked').value;
 const rows={duelo:DATA.by_kind,superficie:DATA.cross_surface,jugador:DATA.player_context}[v];
 bars("#zz-bars",rows,"hold_pct",x=>pct(x,2),r=>r.group,
  r=>"n="+num(r.n)+" · BP/game "+r.bp_faced_per_game.toFixed(4)+" · aces "+pct(r.ace_pct,2));
 document.querySelector("#zz-view-note").textContent={
  duelo:"Hold LL 77.42% contra 79.39% mixto y 79.42% RR (498 partidos LL).",
  superficie:"Brecha LL−RR: dura −1.42 pp, arcilla −1.44, hierba −2.27 (n=51).",
  jugador:"Zurdo en LL 77.42% contra 79.01% en LR; diestro 79.77% en LR y 79.42% en RR."}[v];}
function renderTable(rows){document.querySelector("#zz-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${r.n}</td><td class="num">${pct(r.hold_pct,2)}</td><td class="num">${pct(r.ace_pct,2)}</td><td class="num">${r.bp_faced_per_game.toFixed(4)}</td></tr>`).join("");}
fetch("../data/atp_lefty_vs_lefty.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#zz-table",DATA.lefties_in_ll,renderTable,"n");
 document.querySelectorAll('input[name="zz-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#zz-view-note").textContent="No se pudieron cargar los datos.";});
