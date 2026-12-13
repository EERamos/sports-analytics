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

function render(){const v=document.querySelector('input[name="ro-view"]:checked').value;
 if(v==="persist"){const L={gb_rate:"GB%",fb_rate:"FB%",ev_mean:"EV permitido",xwoba:"xwOBA",hr_pct:"HR%"};
  const rows=Object.keys(L).map(k=>({group:L[k],r:DATA.persistence[k].r}));
  bars("#ro-bars",rows,"r",x=>"r="+x.toFixed(2),r=>r.group,r=>"135 lanzadores · split-half");}
 else if(v==="hr"){bars("#ro-bars",DATA.quintiles_gb,"hr_pct",x=>pct(x,2),r=>r.group,r=>"GB "+pct(r.gb_rate)+" · HR/elevado "+pct(r.hr_per_fb));}
 else{bars("#ro-bars",DATA.quintiles_gb,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"GB "+pct(r.gb_rate)+" · "+r.n.toLocaleString("es")+" BIP");}
 document.querySelector("#ro-view-note").textContent=v==="xw"?"xwOBA por quintil: 0.371 (Q1 elevado) a 0.360 (Q5 rodador).":v==="hr"?"HR/BIP: 5.49% Q1 a 3.68% Q5; HR por elevado plano (~13.5%).":"Persistencia: GB% r=0.66, xwOBA r=0.28, HR% r=0.18.";}
function renderTable(rows){document.querySelector("#ro-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.pitcher}</td><td>${r.team}</td><td class="num">${r.n}</td>
 <td class="num">${pct(r.gb_rate)}</td><td class="num">${pct(r.fb_rate)}</td>
 <td class="num">${r.xwoba}</td><td class="num">${pct(r.hr_pct,2)}</td></tr>`).join("");}
fetch("../data/mlb_gb_fb_pitchers.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ro-table",d.pitchers,renderTable,"gb_rate");
 document.querySelectorAll('input[name="ro-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ro-view-note").textContent="No se pudieron cargar los datos.";});
