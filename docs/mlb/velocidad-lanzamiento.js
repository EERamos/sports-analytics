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
const num=v=>v.toLocaleString("es");
let DATA=null;
function render(){const v=document.querySelector('input[name="vl-view"]:checked').value;
 if(v==="xwoba"){bars("#vl-bars",DATA.by_band,"xwoba",x=>x.toFixed(3),r=>r.group+" mph",r=>"n="+num(r.n)+" · HR "+pct(r.hr_pct)+" · rectas "+pct(r.fastball_share,0));}
 else if(v==="recta"){const rows=DATA.by_family_band.filter(r=>r.family==="Recta");
  bars("#vl-bars",rows,"ev_mean",x=>x.toFixed(1),r=>r.band+" mph",r=>"n="+num(r.n)+" · xwOBA "+r.xwoba.toFixed(3));}
 else if(v==="primero"){bars("#vl-bars",DATA.first_pitch_by_band,"xwoba",x=>x.toFixed(3),r=>r.group+" mph",r=>"n="+num(r.n)+" · EV "+r.ev_mean.toFixed(1)+" · HR "+pct(r.hr_pct));}
 else{bars("#vl-bars",DATA.by_band,"ev_mean",x=>x.toFixed(1),r=>r.group+" mph",r=>"n="+num(r.n)+" · hard-hit "+pct(r.hard_hit_pct)+" · rectas "+pct(r.fastball_share,0));}
 document.querySelector("#vl-view-note").textContent=v==="xwoba"?"xwOBA pico a 90–93 (0.373); a 99+ cae a 0.338 con HR 2.5%.":v==="recta"?"Solo recta: EV 89.8 a 90–93, 90.0 a 93–95, 88.2 a 99+. No es composición.":v==="primero"?"0-0: rompiente 80–85 se castiga (0.382); 99+ se respeta (0.328). n=20,477 BIP.":"EV medio pico 90.0 contra 93–95; contra 99+ baja a 88.2. Condicional a contacto.";}
function renderTable(rows){document.querySelector("#vl-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${num(r.n)}</td>
 <td class="num">${r.slope==null?"—":r.slope.toFixed(3)}</td><td class="num">${r.ev_mean.toFixed(1)}</td>
 <td class="num">${r.ev_vs_97plus==null?"—":r.ev_vs_97plus.toFixed(1)}</td>
 <td class="num">${r.diff_fast_slow==null?"—":r.diff_fast_slow.toFixed(1)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_speed.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#vl-table",d.batters,renderTable,"slope");
 document.querySelectorAll('input[name="vl-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#vl-view-note").textContent="No se pudieron cargar los datos.";});
