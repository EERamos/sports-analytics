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

function render(){const v=document.querySelector('input[name="db-view"]:checked').value;
 if(v==="ev"){bars("#db-bars",DATA.by_ev,"dist_mean",x=>x.toFixed(1)+" ft",r=>r.group,r=>"n="+num(r.n)+" · 400+ "+pct(r.over400_pct)+" · HR "+pct(r.hr_pct));}
 else if(v==="angulo"){bars("#db-bars",DATA.by_la,"dist_mean",x=>x.toFixed(1)+" ft",r=>r.group,r=>"n="+num(r.n)+" · 400+ "+pct(r.over400_pct)+" · HR "+pct(r.hr_pct));}
 else if(v==="resultado"){bars("#db-bars",DATA.by_event,"dist_mean",x=>x.toFixed(1)+" ft",r=>r.group,r=>"n="+num(r.n)+" · mediana "+r.dist_median+" · 400+ "+pct(r.over400_pct));}
 else{bars("#db-bars",DATA.by_bb,"dist_mean",x=>x.toFixed(1)+" ft",r=>r.group,r=>"n="+num(r.n)+" · mediana "+r.dist_median+" · 400+ "+pct(r.over400_pct));}
 document.querySelector("#db-view-note").textContent=v==="ev"?"La cola 400+ despega con EV: 17.2% a 105+ mph contra 0.4% a 95-100.":v==="angulo"?"25-35°: 334.4 ft de media y 23.0% de jonrón. Bajo 0°, 11.8 ft.":v==="resultado"?"Jonrón medio 396.5 ft; el out en juego promedia 159.6 con cola larga de elevados.":"Elevado 313.8 ft, línea 249.2, rodado 33.2: el perfil explica la persistencia.";}
function renderTable(rows){document.querySelector("#db-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${num(r.n)}</td><td class="num">${r.dist_mean}</td><td class="num">${r.dist_median}</td><td class="num">${pct(r.over400_pct)}</td><td class="num">${pct(r.hr_pct)}</td><td class="num">${r.ev_mean}</td></tr>`).join("");}
fetch("../data/mlb_batted_ball_distance.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#db-table",DATA.parks,renderTable,"dist_mean");
 document.querySelectorAll('input[name="db-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#db-view-note").textContent="No se pudieron cargar los datos.";});
