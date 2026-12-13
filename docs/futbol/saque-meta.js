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

function render(){const v=document.querySelector('input[name="sm-view"]:checked').value;
 if(v==="altura"){bars("#sm-bars",DATA.by_height,"retain30_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · completa "+pct(r.complete_pct)+" · long. "+r.length_mean);}
 else if(v==="zona"){bars("#sm-bars",DATA.by_zone,"retain30_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · completa "+pct(r.complete_pct)+" · xT destino "+r.xt_end_mean.toFixed(3));}
 else if(v==="tercio"){bars("#sm-bars",DATA.by_length,"final_third_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · xG posesión "+r.xg_poss_per.toFixed(4));}
 else{bars("#sm-bars",DATA.by_length,"retain30_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · completa "+pct(r.complete_pct)+" · retiene 15 s "+pct(r.retain15_pct));}
 document.querySelector("#sm-view-note").textContent=v==="altura"?"Raso retiene 60.8% a 30 s; alto 38.2%. La altura casi es la longitud.":v==="zona"?"Destino en campo rival (60+): completa 34.9% y retiene 38.3%, pese al mejor xT de destino.":v==="tercio"?"El corto llega más al último tercio (77.2%) que el largo (63.3%): rifarla no compra territorio neto.":"Corto <20 retiene 60.3% a 30 s; largo 50+ solo 38.1%.";}
function renderTable(rows){document.querySelector("#sm-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.n}</td><td class="num">${pct(r.short_pct)}</td><td class="num">${pct(r.complete_pct)}</td><td class="num">${pct(r.retain30_pct)}</td><td class="num">${pct(r.final_third_pct)}</td><td class="num">${r.xg_poss_per.toFixed(4)}</td></tr>`).join("");}
fetch("../data/wc2022_goal_kick_buildup.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sm-table",DATA.teams,renderTable,"retain30_pct");
 document.querySelectorAll('input[name="sm-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sm-view-note").textContent="No se pudieron cargar los datos.";});
