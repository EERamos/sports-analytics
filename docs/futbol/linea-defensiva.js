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

function render(){const v=document.querySelector('input[name="ld-view"]:checked').value;
 if(v==="tiro"){bars("#ld-bars",DATA.by_shot_x,"height_mean",x=>x.toFixed(1),r=>r.group,r=>"n="+num(r.n)+" · xG/tiro "+r.xg_per_shot.toFixed(4));}
 else if(v==="periodo"){bars("#ld-bars",DATA.by_period,"height_mean",x=>x.toFixed(1),r=>r.group,r=>"n="+num(r.n)+" · xG/tiro "+r.xg_per_shot.toFixed(4));}
 else if(v==="gol"){bars("#ld-bars",DATA.by_height,"goal_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · x tirador "+r.shooter_x_mean);}
 else{bars("#ld-bars",DATA.by_height,"xg_per_shot",x=>x.toFixed(4),r=>r.group,r=>"n="+num(r.n)+" · x tirador "+r.shooter_x_mean+" · gol "+pct(r.goal_pct));}
 document.querySelector("#ld-view-note").textContent=v==="tiro"?"Tiros desde x=102+ llegan con la línea a 7.1 de la portería; desde lejos, a 18.5. Geometría, no solo estilo.":v==="periodo"?"La altura apenas cambia por periodo (9.5 en el 1º, 9.7 en el 2º): no hay hundimiento sistemático al final.":v==="gol"?"Gol por tiro: 13.0% con línea hundida, 3.4% adelantada. Condicionado a tiro concedido.":"Línea hundida <10 concede 0.1229 xG/tiro; adelantada 15+, 0.0447.";}
function renderTable(rows){document.querySelector("#ld-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.defending}</td><td class="num">${r.n}</td><td class="num">${r.height_mean.toFixed(1)}</td><td class="num">${r.xg_per_shot.toFixed(4)}</td><td class="num">${pct(r.goal_pct)}</td><td class="num">${r.offsides_per_match.toFixed(2)}</td></tr>`).join("");}
fetch("../data/wc2022_defensive_line_height.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ld-table",DATA.defending_teams,renderTable,"height_mean");
 document.querySelectorAll('input[name="ld-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ld-view-note").textContent="No se pudieron cargar los datos.";});
