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
const fx=(v,d=3)=>v==null?"—":v.toFixed(d);
const sg=(v,d=2)=>v==null?"—":(v>0?"+":"")+v.toFixed(d);
let DATA=null;
function render(){const v=document.querySelector('input[name="eimax-view"]:checked').value;
 const cfg={group:[DATA.by_share_group,"joint_entropy_bits",x=>x.toFixed(3)],fine:[DATA.fine_bands,"joint_entropy_bits",x=>x.toFixed(3)],nosingle:[DATA.no_single_groups,"joint_entropy_bits",x=>x.toFixed(3)],first:[DATA.first_pass_only,"joint_entropy_bits",x=>x.toFixed(3)],long:[DATA.longposs_only,"joint_entropy_bits",x=>x.toFixed(3)],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#eimax-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" grupos"):("pases "+num(r.passes)+" · acierto "+pct(r.complete_pct,1)+" · tiro "+pct(r.shot_possession_pct,1)));
 document.querySelector("#eimax-view-note").textContent={group:"<3 s: 4.987; [3,5) 5.257; [5,8) 5.251; ≥8 s 5.260 bits.",fine:"Banda fina (0,3) marca 4.802 bits sin la mecánica de 1 pase.",nosingle:"Sin posesiones de 1 pase: banda <3 s baja a 4.802 bits.",first:"Solo 1º pase por banda de intervalo máximo.",long:"Posesión 5+ pases: tiro 4.72% en <3 s y 20.78% en ≥8 s.",corr:"Entropía vs tiro r=0.493 (6 bandas finas, mecánica declarada)."}[v];}
function renderTable(rows){document.querySelector("#eimax-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.passes)}</td><td class="num">${fx(r.joint_entropy_bits)}</td><td class="num">${pct(r.complete_pct,1)}</td><td class="num">${fx(r.xt_per_pass,4)}</td><td class="num">${pct(r.shot_possession_pct,1)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_entropy_possession_interval_max.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#eimax-view-table",DATA.by_share_group,renderTable,"joint_entropy_bits");
 document.querySelectorAll('input[name="eimax-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#eimax-view-note").textContent="No se pudieron cargar los datos.";});
