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

function render(){const v=document.querySelector('input[name="ps-view"]:checked').value;
 const sub=r=>"n="+num(r.n)+" · esperado Elo "+pct(r.a_expected)+" · residuo +"+r.resid_pp+" pp · decisivo "+pct(r.deciding_pct);
 if(v==="elo"){bars("#ps-bars",DATA.by_gap,"a_win_pct",x=>pct(x),r=>r.group,sub);}
 else if(v==="margen"){bars("#ps-bars",DATA.by_margin,"a_win_pct",x=>pct(x),r=>r.group,sub);}
 else if(v==="superficie"){bars("#ps-bars",DATA.by_surface,"a_win_pct",x=>pct(x),r=>r.group,sub);}
 else{bars("#ps-bars",DATA.by_format,"a_win_pct",x=>pct(x),r=>r.group,sub);}
 document.querySelector("#ps-view-note").textContent=v==="elo"?"No favorito por 200+ Elo que gana el primero: 53.7% del partido contra 17.5% esperado.":v==="margen"?"6-0/6-1 deja 86.9%; tiebreak, 75.6%. El margen ordena, no sentencia.":v==="superficie"?"Tierra: residuo +25.9 pp. Hierba: +23.3 pp.":"Bo3 81.0% contra Bo5 77.6%; si hay decisivo, quien ganó el primero lo gana solo 47.9%.";}
function renderTable(rows){document.querySelector("#ps-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${num(r.won_first_n)}</td><td class="num">${pct(r.win_after_won_first)}</td><td class="num">${num(r.lost_first_n)}</td><td class="num">${pct(r.win_after_lost_first)}</td><td class="num">${pct(r.gap)}</td></tr>`).join("");}
fetch("../data/atp_first_set_path.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ps-table",DATA.players_comeback,renderTable,"win_after_lost_first");
 document.querySelectorAll('input[name="ps-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ps-view-note").textContent="No se pudieron cargar los datos.";});
