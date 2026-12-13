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

function render(){const v=document.querySelector('input[name="sb-view"]:checked').value;
 const conf={categoria:[DATA.by_category,"share","Destino en 15 s: ataque 19.76%, sin bola viva 38.92%."],
  centralidad:[DATA.by_centrality,"second_shot_pct","Atajada abierta: segundo tiro 18.33%; central 7.41%."],
  altura:[DATA.by_height,"goal15_pct","Atajada baja: gol en 15 s 4.23% (6 de 8 goles)."],
  xg:[DATA.by_xg,"second_shot_pct","xG atajado 0.25+: segundo tiro 22.50%."]}[v];
 bars("#sb-bars",conf[0],conf[1],x=>pct(x,2),r=>r.group,r=>"n="+num(r.n));
 document.querySelector("#sb-view-note").textContent=conf[2];}
function renderTable(rows){document.querySelector("#sb-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.gk}</td><td class="num">${r.n}</td><td class="num">${pct(r.atk_ball_pct,2)}</td><td class="num">${pct(r.second_shot_pct,2)}</td><td class="num">${r.goals15}</td></tr>`).join("");}
fetch("../data/wc2022_second_ball.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sb-table",DATA.goalkeepers,renderTable,"second_shot_pct");
 document.querySelectorAll('input[name="sb-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sb-view-note").textContent="No se pudieron cargar los datos.";});
