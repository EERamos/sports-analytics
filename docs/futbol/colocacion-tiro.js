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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);

let DATA=null;
function render(){const v=document.querySelector('input[name="ct-view"]:checked').value;
 if(v==="altura"){bars("#ct-bars",DATA.height,"goal_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · atajada "+pct(r.save_pct));}
 else if(v==="rejilla"){bars("#ct-bars",DATA.grid,"difficulty_index",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · gol crudo "+pct(r.goal_pct));}
 else if(v==="esquina"){bars("#ct-bars",DATA.corner_bands,"goal_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · xG/tiro "+r.xg_per_shot.toFixed(3));}
 else{bars("#ct-bars",DATA.lateral,"goal_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · atajada "+pct(r.save_pct)+" · xG/tiro "+r.xg_per_shot.toFixed(3));}
 document.querySelector("#ct-view-note").textContent=v==="altura"?"Raso z<0.5: 39.9% gol; alto z 1.5+: 24.9% (proyección recta, ver aviso).":v==="rejilla"?"Lateral-bajo encabeza el índice encogido (53.3%); centro-medio/alto, ~16.9%.":v==="esquina"?"A <1 de la esquina: 64.3% gol; a 3+: 11.6%, con xG parecido.":"Pegado al poste |y-40| 3+: 66.3% gol; centro <1: 12.2%.";}
function renderTable(rows){document.querySelector("#ct-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.n}</td><td class="num">${r.goals}</td><td class="num">${pct(r.goal_pct)}</td><td class="num">${pct(r.corner_share)}</td><td class="num">${r.abs_y_mean.toFixed(2)}</td></tr>`).join("");}
fetch("../data/wc2022_placement.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ct-table",DATA.teams,renderTable,"corner_share");
 document.querySelectorAll('input[name="ct-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ct-view-note").textContent="No se pudieron cargar los datos.";});
