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
function render(){const v=document.querySelector('input[name="tp-view"]:checked').value;
 if(v==="tempo"){bars("#tp-bars",DATA.by_tempo_neutral,"resid_epa",x=>sgn(x,3),r=>r.group,r=>"n="+num(r.n)+" · EPA "+sgn(r.epa,3));}
 else if(v==="down"){bars("#tp-bars",DATA.by_down,"resid_epa",x=>sgn(x,3),r=>r.group,r=>"n="+num(r.n)+" · éxito "+pct(r.success_pct));}
 else if(v==="anio"){bars("#tp-bars",DATA.by_year,"no_huddle_share",x=>pct(x),r=>r.group,r=>"EPA no-huddle "+sgn(r.epa_no_huddle,3)+" · huddle "+sgn(r.epa_huddle,3));}
 else{bars("#tp-bars",DATA.by_situation,"resid_epa",x=>sgn(x,3),r=>r.group,r=>"n="+num(r.n)+" · cuota "+pct(r.share_of_situation)+" · EPA "+sgn(r.epa,3));}
 document.querySelector("#tp-view-note").textContent=v==="tempo"?"Neutral 16–25 s: residuo +0.014; ≤15 s: −0.085 (el proxy incluye la jugada previa).":v==="down"?"3er down no-huddle residuo +0.064; 1º, −0.006.":v==="anio"?"Cuota no-huddle: 12.2% en 2024, 7.0% en 2026 (incompleto).":"Neutral no-huddle +0.036; perdiendo 9+ en el 4º, −0.017.";}
function renderTable(rows){{document.querySelector("#tp-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${num(r.neutral_plays)}</td><td class="num">${pct(r.no_huddle_share_neutral)}</td><td class="num">${r.resid_no_huddle==null?"-":sgn(r.resid_no_huddle,3)}</td><td class="num">${sgn(r.epa_neutral,3)}</td></tr>`).join("");}}
fetch("../data/nfl_tempo.json").then(r=>r.json()).then(d=>{{DATA=d;render();
 sortable("#tp-table",DATA.teams,renderTable,"no_huddle_share_neutral");
 document.querySelectorAll('input[name="tp-view"]').forEach(el=>el.addEventListener("change",render));
}}).catch(()=>{{document.querySelector("#tp-view-note").textContent="No se pudieron cargar los datos.";}});
