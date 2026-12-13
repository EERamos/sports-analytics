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
function render(){const v=document.querySelector('input[name="rb-view"]:checked').value;
 if(v==="previo"){bars("#rb-bars",DATA.by_prev,"xg_per_shot",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · conv "+pct(r.conv_pct)+" · mediana "+r.gap_median_s+" s");}
 else if(v==="gap"){bars("#rb-bars",DATA.by_gap,"conv_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · xG/tiro "+r.xg_per_shot.toFixed(3));}
 else if(v==="banda"){bars("#rb-bars",DATA.by_band,"gmxg_per100",x=>sgn(x),r=>r.group,r=>"n="+num(r.n)+" · goles="+r.goals);}
 else{bars("#rb-bars",DATA.by_order,"xg_per_shot",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · conv "+pct(r.conv_pct)+" · goles-xG/100 "+sgn(r.gmxg_per100));}
 document.querySelector("#rb-view-note").textContent=v==="previo"?"Tras atajada 0.215 xG/tiro (40); tras bloqueo 0.112 (85); tras poste 0 goles en 9.":v==="gap"?"≤3 s: 19.0% de conversión (15/79); 4–5 s: 0/20.":v==="banda"?"xG .35+ segunda ocasión −10.78/100 (10/20) contra +13.43 del primer tiro.":"2ª ocasión 0.150 xG/tiro contra 0.090 del primer tiro.";}
function renderTable(rows){{document.querySelector("#rb-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.shots}</td><td class="num">${r.second_shots}</td><td class="num">${pct(r.second_share)}</td><td class="num">${r.second_goals}</td><td class="num">${r.second_xg_per_shot.toFixed(3)}</td></tr>`).join("");}}
fetch("../data/wc2022_rebound.json").then(r=>r.json()).then(d=>{{DATA=d;render();
 sortable("#rb-table",DATA.teams,renderTable,"second_shots");
 document.querySelectorAll('input[name="rb-view"]').forEach(el=>el.addEventListener("change",render));
}}).catch(()=>{{document.querySelector("#rb-view-note").textContent="No se pudieron cargar los datos.";}});
