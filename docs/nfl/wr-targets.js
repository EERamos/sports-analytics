"use strict";
/* WR target share NFL. Datos: data/nfl_wr_target_share.json */

function bars(el,rows,key,fmt,nameFn,subFn){const vals=rows.map(r=>r[key]).filter(v=>v!=null);
 const lo=Math.min(0,...vals),hi=Math.max(0,...vals),span=hi-lo||1;
 document.querySelector(el).innerHTML=rows.map(r=>{const v=r[key];
  const left=((Math.min(0,v)-lo)/span)*100,width=(Math.abs(v)/span)*100;
  return `<div class="bar-row"><span class="bar-name">${nameFn(r)}<span class="bar-team">${subFn(r)}</span></span>
  <span class="bar-track"><span class="bar-fill${v<0?" neg":""}" style="left:${left}%;width:${width}%"></span>
  ${lo<0?`<span class="bar-zero" style="left:${((0-lo)/span)*100}%"></span>`:""}</span>
  <span class="bar-val">${fmt(v)}</span></div>`;}).join("");}
function scatter(svgSel,tipSel,rows,xFn,yFn,opts){const svg=document.querySelector(svgSel),tip=document.querySelector(tipSel);
 const W=1200,H=svg.viewBox.baseVal.height,m={l:90,r:40,t:44,b:76};
 let x0=Math.min(...rows.map(xFn)),x1=Math.max(...rows.map(xFn)),y0=Math.min(...rows.map(yFn)),y1=Math.max(...rows.map(yFn));
 const px=(x1-x0)*.06||1,py=(y1-y0)*.1||1;x0-=px;x1+=px;y0-=py;y1+=py;
 if(opts.yZero){y0=Math.min(y0,0);y1=Math.max(y1,0);}
 const X=v=>m.l+((v-x0)/(x1-x0))*(W-m.l-m.r),Y=v=>H-m.b-((v-y0)/(y1-y0))*(H-m.t-m.b);
 let html=`<text x="${W-m.r}" y="${H-22}" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="17">${opts.xLabel}</text>
 <text x="24" y="${m.t-12}" font-family="IBM Plex Mono,monospace" font-size="17">${opts.yLabel}</text>`;
 if(opts.yZero)html+=`<line x1="${m.l}" x2="${W-m.r}" y1="${Y(0)}" y2="${Y(0)}" stroke="#1a1712" stroke-width="1.5"/>`;
 rows.forEach((r,i)=>{html+=`<g class="pt" tabindex="0" role="img" data-i="${i}" aria-label="${opts.label(r)}">
  <circle cx="${X(xFn(r))}" cy="${Y(yFn(r))}" r="${opts.radius?opts.radius(r):8}" fill="${opts.fill?opts.fill(r):"#c8102e"}" fill-opacity="0.78" stroke="#1a1712"/></g>`;
  if(opts.text&&opts.text(r))html+=`<text x="${X(xFn(r))+12}" y="${Y(yFn(r))+5}" font-size="16.5" font-family="Newsreader,serif">${opts.text(r)}</text>`;});
 svg.innerHTML=html;
 svg.querySelectorAll(".pt").forEach(g=>{const r=rows[Number(g.dataset.i)];
  const show=()=>{tip.innerHTML=opts.tip(r);const wrap=svg.parentElement.getBoundingClientRect();tip.hidden=false;
   tip.style.left=Math.min(wrap.width-290,Math.max(4,(X(xFn(r))/W)*wrap.width+10))+"px";
   tip.style.top=Math.max(4,(Y(yFn(r))/H)*wrap.height-12)+"px";};
  g.addEventListener("mouseenter",show);g.addEventListener("focus",show);g.addEventListener("click",show);
  g.addEventListener("mouseleave",()=>{tip.hidden=true;});g.addEventListener("blur",()=>{tip.hidden=true;});});}
function sortable(tableSel,rows,render,defaultKey){let key=defaultKey,dir=-1;
 const draw=()=>render(rows.slice().sort((a,b)=>dir*(((a[key]??-Infinity))-((b[key]??-Infinity)))));
 document.querySelectorAll(tableSel+" th.sortable").forEach(th=>{th.addEventListener("click",()=>{
  if(key===th.dataset.key)dir*=-1;else{key=th.dataset.key;dir=-1;}draw();});});draw();}

let DATA=null;
function renderBars(){const v=document.querySelector('input[name="wr-rank"]:checked').value;
 if(v==="share"){const rows=DATA.seasons_min80.slice(0,15);
  bars("#wr-bars",rows,"target_share",x=>(100*x).toFixed(1)+"%",r=>r.player,
    r=>`${r.team} ${r.season} · ${r.targets} tgt · EPA/tgt ${r.epa_per_target>=0?"+":""}${r.epa_per_target.toFixed(3)}`);
  document.querySelector("#wr-note").textContent="Cuota = targets del jugador / targets de su equipo (mín. 80). 2026 en curso, semanas 1–14.";}
 else if(v==="epa_season"){const rows=DATA.seasons_min80.slice().sort((a,b)=>b.epa_per_target-a.epa_per_target).slice(0,15);
  bars("#wr-bars",rows,"epa_per_target",x=>(x>=0?"+":"")+x.toFixed(3),r=>r.player,
    r=>`${r.team} ${r.season} · ${r.targets} tgt · cuota ${(100*r.target_share).toFixed(1)}%`);
  document.querySelector("#wr-note").textContent="EPA por target de temporada (mín. 80). Media WR: +0.180.";}
 else{const rows=DATA.career_min300.slice(0,15);
  bars("#wr-bars",rows,"epa_per_target",x=>(x>=0?"+":"")+x.toFixed(3),r=>r.player,
    r=>`${r.targets} tgt 2021–2026 · aDOT ${r.adot}`);
  document.querySelector("#wr-note").textContent="EPA por target en la ventana completa (mín. 300 targets).";}}
function renderTable(rows){document.querySelector("#wr-table tbody").innerHTML=rows.slice(0,40).map(r=>`<tr>
 <td class="player">${r.player}</td><td class="team-cell">${r.team}</td>
 <td class="num">${r.season}</td><td class="num">${r.targets}</td>
 <td class="num">${(100*r.target_share).toFixed(1)}%</td>
 <td class="num">${r.epa_per_target>=0?"+":""}${r.epa_per_target.toFixed(3)}</td>
 <td class="num">${(100*r.catch_pct).toFixed(1)}%</td><td class="num">${r.adot}</td>
 <td class="num">${r.yards_per_target.toFixed(2)}</td></tr>`).join("");}
fetch("../data/nfl_wr_target_share.json").then(r=>r.json()).then(d=>{DATA=d;renderBars();
 scatter("#wr-scatter","#wr-tooltip",d.seasons_min80,r=>100*r.target_share,r=>r.epa_per_target,{
  xLabel:"cuota de targets del equipo (%) →",yLabel:"EPA / target",yZero:true,
  label:r=>`${r.player} ${r.season}: ${(100*r.target_share).toFixed(1)}% cuota, EPA/target ${r.epa_per_target}`,
  text:r=>(r.player==="J.Smith-Njigba"&&r.season===2026)||(r.player==="C.Kupp"&&r.season===2021)||(r.player==="B.Aiyuk"&&r.season===2023)?r.player:"",
  tip:r=>`<strong>${r.player}</strong> · ${r.team} ${r.season}<br>Cuota ${(100*r.target_share).toFixed(1)}% · ${r.targets} targets<br>EPA/target ${r.epa_per_target>=0?"+":""}${r.epa_per_target.toFixed(3)} · aDOT ${r.adot}`});
 sortable("#wr-table",d.seasons_min80,renderTable,"target_share");
 document.querySelectorAll('input[name="wr-rank"]').forEach(el=>el.addEventListener("change",renderBars));
}).catch(()=>{document.querySelector("#wr-note").textContent="No se pudieron cargar los datos.";});
