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
const fx=(v,d=3)=>v==null?"-":v.toFixed(d);
const sg=(v,d=2)=>(v>0?"+":"")+v.toFixed(d);
let DATA=null;
function render(){const v=document.querySelector('input[name="ecl-view"]:checked').value;
 const cfg={group:[DATA.by_share_group,"joint_entropy_bits",x=>x.toFixed(3)],fine:[DATA.fine_bands,"joint_entropy_bits",x=>x.toFixed(3)],strict:[DATA.strict_groups,"joint_entropy_bits",x=>x.toFixed(3)],first:[DATA.first_pass_only,"joint_entropy_bits",x=>x.toFixed(3)],long:[DATA.long_only,"joint_entropy_bits",x=>x.toFixed(3)],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#ecl-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" grupos"):("pases "+num(r.passes)+" · acierto "+pct(r.complete_pct,1)+" · xT/pase "+fx(r.xt_per_pass,4)));
 document.querySelector("#ecl-view-note").textContent={group:"Cuota <25% = 5.066; [25,40%) 5.177; [40,55%) 5.231; ≥55% 5.221 bits.",fine:"Banda fina <15% se desploma a 4.967; ≥60% marca 5.223.",strict:"Cuota estricta |Δy|>|Δx|+5: ≥55% pica en 5.274 bits.",first:"Solo 1º pase: [40,55%) 5.012 contra <25% 4.917.",long:"Posesión 5+ pases: [40,55%) 5.218 contra ≥55% 5.210.",corr:"Pases/posesión vs entropía r=0.960 (5 bandas finas)."}[v];}
function renderTable(rows){document.querySelector("#ecl-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.passes)}</td><td class="num">${fx(r.joint_entropy_bits)}</td><td class="num">${pct(r.complete_pct,1)}</td><td class="num">${fx(r.xt_per_pass,4)}</td><td class="num">${pct(r.shot_possession_pct,1)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_entropy_possession_lateral_share.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ecl-view-table",DATA.by_share_group,renderTable,"joint_entropy_bits");
 document.querySelectorAll('input[name="ecl-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ecl-view-note").textContent="No se pudieron cargar los datos.";});
