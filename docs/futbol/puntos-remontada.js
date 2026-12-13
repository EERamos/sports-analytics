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
function render(){const v=document.querySelector('input[name="rm-view"]:checked').value;
 if(v==="minuto"){bars("#rm-bars",DATA.by_minute,"rescue_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · "+r.win+"-"+r.draw+"-"+r.loss);}
 else if(v==="xg"){bars("#rm-bars",DATA.by_xg,"rescue_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · "+r.points+" pts");}
 else{bars("#rm-bars",DATA.by_deficit,"rescue_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · "+r.win+"-"+r.draw+"-"+r.loss);}
 document.querySelector("#rm-view-note").textContent=v==="minuto"?"Empezar a perder antes del 30' rescata 34.8%; al 76'+, 12.5%.":v==="xg"?"Ganando el xG total aun perdiendo: 37.0% de rescate; perdiendo el xG: 18.0%.":"Déficit máximo de uno: 42.4% de rescate. De dos o más: 9.1% y cero victorias.";}
function renderTable(rows){document.querySelector("#rm-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.trailed_matches}</td><td class="num">${r.comeback_wins}</td><td class="num">${r.points_from_losing}</td><td class="num">${r.points_dropped_from_winning}</td></tr>`).join("");}
fetch("../data/wc2022_comeback.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#rm-table",DATA.teams,renderTable,"points_from_losing");
 document.querySelectorAll('input[name="rm-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#rm-view-note").textContent="No se pudieron cargar los datos.";});
