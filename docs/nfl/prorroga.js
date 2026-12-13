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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;

const DRIVE_ES={"Punt":"Despeje","Touchdown":"Touchdown","Field goal":"Field goal",
 "Turnover":"Turnover","Turnover on downs":"Turnover en downs",
 "Missed field goal":"FG fallado","Opp touchdown":"TD defensivo rival"};
const VIEWS={era:["by_era","Victoria de la primera posesión (sin empates) por era de regla."],
 drive:["by_first_drive","Victoria de la primera posesión según resultado de su primer drive."],
 home:["by_fp_home","Victoria según quién recibe primero."]};
function render(){const v=document.querySelector('input[name="ot-view"]:checked').value;
 const [key,note]=VIEWS[v];
 const rows=DATA[key].map(r=>({...r,label:DRIVE_ES[r.group]||r.group}));
 bars("#ot-bars",rows,"fp_win_rate_no_ties",x=>pct(x),r=>r.label,
  r=>`${r.fp_wins} victorias · ${r.ties} empates · n=${r.n}`);
 document.querySelector("#ot-view-note").textContent=note;}
function renderTable(rows){document.querySelector("#ot-table tbody").innerHTML=rows.map(r=>`<tr>
 <td>${r.date}</td><td>${r.away} @ ${r.home}</td><td>${r.first_poss}</td>
 <td>${DRIVE_ES[r.first_drive_result]||r.first_drive_result}</td><td>${r.winner}</td>
 <td class="num">${r.season}</td><td class="num">${r.drives}</td></tr>`).join("");}
fetch("../data/nfl_overtime.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ot-table",d.games,renderTable,"season");
 document.querySelectorAll('input[name="ot-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ot-view-note").textContent="No se pudieron cargar los datos.";});
