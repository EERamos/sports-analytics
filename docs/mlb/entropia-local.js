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
const sg=(v,d=2)=>(v>0?"+":"")+v.toFixed(d);
let DATA=null;

function render(){const v=document.querySelector('input[name="el-view"]:checked').value;
 const cfg={side:[DATA.by_side,"entropy_bits",x=>x.toFixed(3)],
  teams:[DATA.teams,"entropy_gap_bits",x=>sg(x,3)],
  corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#el-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="corr"?("n="+r.teams+" equipos")
   :v==="teams"?("casa "+r.entropy_home.toFixed(3)+" · fuera "+r.entropy_away.toFixed(3)+" · BIP "+num(r.bip_home)+"/"+num(r.bip_away))
   :("BIP "+num(r.bip)+" · xwOBA "+r.xwoba.toFixed(3)+" · HR/BIP "+pct(r.hr_share,1)));
 document.querySelector("#el-view-note").textContent={
  side:"Local 2.852 bits; visitante 2.859: brecha de −0.007, nada.",
  teams:"Arizona +0.102; Filadelfia −0.085; solo 10 de 30 abren más en casa.",
  corr:"Casa contra fuera por equipo r=0.863 (30 equipos)."}[v];}
function renderTable(rows){document.querySelector("#el-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${num(r.bip_home)}</td><td class="num">${fx(r.entropy_home)}</td><td class="num">${fx(r.entropy_away)}</td><td class="num">${sg(r.entropy_gap_bits,3)}</td><td class="num">${sg(r.xwoba_gap,3)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_entropy_home_away.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#el-view-table",DATA.teams,renderTable,"entropy_gap_bits");
 document.querySelectorAll('input[name="el-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#el-view-note").textContent="No se pudieron cargar los datos.";});
