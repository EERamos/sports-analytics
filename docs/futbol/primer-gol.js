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
function render(){const v=document.querySelector('input[name="pg-view"]:checked').value;
 if(v==="xg"){bars("#pr-bars",DATA.by_xg,"win_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · "+r.win+"-"+r.draw+"-"+r.loss);}
 else if(v==="fase"){bars("#pr-bars",DATA.by_stage,"win_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · sin perder "+pct(r.unbeaten_pct));}
 else{bars("#pr-bars",DATA.by_minute,"win_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · "+r.win+"-"+r.draw+"-"+r.loss);}
 document.querySelector("#pr-view-note").textContent=v==="xg"?"Anotando primero y perdiendo el xG total aun se gana 68.2%. De penal, 57.1%.":v==="fase"?"Grupos 76.2% de victorias; eliminatoria 73.3% y cero derrotas en juego, 13 de 15 avanzan.":"Gol 0-15: 57.1% de victorias y 5 de las 6 derrotas. Gol 46-60: 7 de 7.";}
function renderTable(rows){document.querySelector("#pr-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.matches_with_goal}</td><td class="num">${r.scored_first}</td><td class="num">${r.first_win}-${r.first_draw}-${r.first_loss}</td><td class="num">${r.conceded_first}</td></tr>`).join("");}
fetch("../data/wc2022_first_goal.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pr-table",DATA.teams,renderTable,"scored_first");
 document.querySelectorAll('input[name="pg-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pr-view-note").textContent="No se pudieron cargar los datos.";});
