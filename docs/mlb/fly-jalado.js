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
function render(){const v=document.querySelector('input[name="fj-view"]:checked').value;
 if(v==="hr"){bars("#fj-bars",DATA.by_stand,"hr_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · xwOBA "+r.xwoba.toFixed(3));}
 else if(v==="quintiles"){bars("#fj-bars",DATA.quintiles,"pulled_h2",x=>pct(x),r=>r.group,r=>"mitad 1 "+pct(r.pulled_h1)+" · xwOBA mitad 2 "+r.xwoba_h2.toFixed(3));}
 else if(v==="ev"){bars("#fj-bars",DATA.by_sector,"ev_mean",x=>x.toFixed(1),r=>r.group,r=>"n="+num(r.n)+" · ángulo "+r.la_mean.toFixed(1)+"°");}
 else{bars("#fj-bars",DATA.by_sector,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · cuota "+pct(r.share_of_flies)+" · HR "+pct(r.hr_pct));}
 document.querySelector("#fj-view-note").textContent=v==="hr"?"HR jalado: zurdo 36.9%, diestro 36.4%; opuesto ~5%.":v==="quintiles"?"Q5 43.7%→39.8%, Q1 16.2%→22.2%: regresión parcial, rasgo claro.":v==="ev"?"EV jalado 95.1 mph, centro 92.7, opuesto 88.6.":"xwOBA jalado 0.608, centro 0.444, opuesto 0.215.";}
function renderTable(rows){document.querySelector("#fj-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.batter} <span class="bar-team">${r.stand}</span></td><td class="num">${r.flies}</td>
 <td class="num">${pct(r.pulled_share)}</td><td class="num">${r.pulled_hr}</td>
 <td class="num">${r.pulled_xwoba.toFixed(3)}</td><td class="num">${r.pulled_h2==null?"—":pct(r.pulled_h2)}</td></tr>`).join("");}
fetch("../data/mlb_pulled_fly.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#fj-table",d.batters,renderTable,"pulled_share");
 document.querySelectorAll('input[name="fj-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#fj-view-note").textContent="No se pudieron cargar los datos.";});
