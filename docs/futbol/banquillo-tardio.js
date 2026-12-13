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

function render(){const v=document.querySelector('input[name="bt-view"]:checked').value;
 if(v==="tramo"){bars("#bt-bars",DATA.timing,"sub_xg_share",x=>pct(x),r=>r.group+"'",r=>"n="+num(r.shots)+" tiros · "+r.sub_goals+" goles suplentes");}
 else if(v==="estado"){bars("#bt-bars",DATA.proxy_state,"late_xg_share_mean",x=>pct(x),r=>r.group,r=>"n="+num(r.team_matches)+" equipo-partido");}
 else{bars("#bt-bars",DATA.proxy,"late_xg_share_mean",x=>pct(x),r=>r.group,r=>"n="+num(r.team_matches)+" equipo-partido · xG suplentes "+pct(r.bench_share_own));}
 document.querySelector("#bt-view-note").textContent=v==="tramo"?"xG de suplentes: 2.0% antes del 60, 25.3% a los 60-74, 52.8% a los 75-89 y 61.7% desde el 90.":v==="estado"?"Con 3+ suplentes y ganando al 75: cuota 58.4%. Con 3+ y perdiendo: 46.4%. El marcador separa mas que el despliegue.":"Cuota tardia media: 0-1 suplentes al 75 53.2%, 2: 46.7%, 3: 42.8%, 4-5: 55.7%. Sin escalera (r=0.059).";}
function renderTable(rows){document.querySelector("#bt-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.matches}</td><td class="num">${pct(r.late_xg_share)}</td><td class="num">${pct(r.bench_share_own)}</td><td class="num">${r.late_xg.toFixed(2)}</td><td class="num">${r.subs_on_75_per_match.toFixed(2)}</td></tr>`).join("");}
fetch("../data/wc2022_late_bench.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#bt-table",DATA.teams,renderTable,"late_xg_share");
 document.querySelectorAll('input[name="bt-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#bt-view-note").textContent="No se pudieron cargar los datos.";});
