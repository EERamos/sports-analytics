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
function render(){const v=document.querySelector('input[name="sq-view"]:checked').value;
 if(v==="down"){bars("#sq-bars",DATA.by_down.filter(r=>r.kind==="Scramble QB"),"epa",x=>sgn(x,3),r=>r.cut,r=>"n="+num(r.n)+" · residuo "+sgn(r.resid_epa,3)+" · 1er down "+pct(r.first_down_pct));}
 else if(v==="distancia"){bars("#sq-bars",DATA.by_distance,"resid_epa",x=>sgn(x,3),r=>r.group,r=>"n="+num(r.n)+" · EPA "+sgn(r.epa,3));}
 else if(v==="neutral"){bars("#sq-bars",DATA.neutral,"epa",x=>sgn(x,3),r=>r.kind,r=>"n="+num(r.n)+" · residuo "+sgn(r.resid_epa,3)+" · yardas "+r.yards.toFixed(2));}
 else{bars("#sq-bars",DATA.groups,"epa",x=>sgn(x,3),r=>r.group,r=>"n="+num(r.n)+" · residuo "+sgn(r.resid_epa,3)+" · éxito "+pct(r.success_pct));}
 document.querySelector("#sq-view-note").textContent=v==="down"?"Scramble en 4º down: +1.617 EPA (156); en 3º, +0.547. Selección declarada.":v==="distancia"?"Residuo scramble positivo en toda distancia; diseñada QB solo en corto.":v==="neutral"?"En neutral scramble +0.398 EPA contra +0.186 diseñada QB y -0.022 no-QB.":"Scramble +0.404 EPA; diseñada QB +0.191; no-QB -0.024. Jugada rota, no llamada.";}
function renderTable(rows){document.querySelector("#sq-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.qb}</td><td class="num">${r.scrambles}</td><td class="num">${pct(r.scramble_per_dropback_pct)}</td><td class="num">${sgn(r.scramble_epa,3)}</td><td class="num">${r.scramble_yards.toFixed(2)}</td><td class="num">${r.designed_qb_n}</td><td class="num">${r.designed_qb_epa==null?"-":sgn(r.designed_qb_epa,3)}</td></tr>`).join("");}
fetch("../data/nfl_qb_scramble.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sq-table",DATA.qbs,renderTable,"scramble_epa");
 document.querySelectorAll('input[name="sq-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sq-view-note").textContent="No se pudieron cargar los datos.";});
