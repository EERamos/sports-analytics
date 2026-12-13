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
const sgn=(v,d=3)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;
function render(){const v=document.querySelector('input[name="gl-view"]:checked').value;
 if(v==="subtipo"){bars("#gl-bars",DATA.subtypes,"epa",x=>sgn(x),r=>r.group,r=>"n="+r.n.toLocaleString("es")+" · TD "+pct(r.td_pct));}
 else if(v==="cuarta"){bars("#gl-bars",DATA.fourth_down,"go_pct",x=>pct(x),r=>r.group,r=>"va "+r.go+" · FG "+r.fg);}
 else{bars("#gl-bars",DATA.by_yard,"epa",x=>sgn(x),r=>r.group,r=>"n="+r.n.toLocaleString("es")+" · TD "+pct(r.td_pct)+" · TO "+pct(r.turnover_pct,2));}
 document.querySelector("#gl-view-note").textContent=v==="yarda"?"Carrera +0.140 EPA global contra −0.081 del pase; en la 3 el pase anota más pero pierde EPA por turnover.":v==="subtipo"?"Sneak +0.500 EPA; play-action +0.060 contra −0.177 sin engaño. Backfield/box FTN = proxy, sin personnel.":"4ª y gol: se va el 90.6% de la 1, 66.1% de la 2 y 47.4% de la 3.";}
function renderTable(rows){document.querySelector("#gl-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.team}</td><td class="num">${r.n}</td>
 <td class="num">${pct(r.run_share)}</td><td class="num">${sgn(r.epa_run)}</td>
 <td class="num">${sgn(r.epa_pass)}</td><td class="num">${pct(r.td_pct)}</td></tr>`).join("");}
fetch("../data/nfl_goal_line.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#gl-table",d.teams,renderTable,"run_share");
 document.querySelectorAll('input[name="gl-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#gl-view-note").textContent="No se pudieron cargar los datos.";});
