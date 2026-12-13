"use strict";
/* Balón parado WC2022. Datos: data/wc2022_set_pieces.json */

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

const ES={Mexico:"México",Spain:"España",Germany:"Alemania",England:"Inglaterra",Netherlands:"Países Bajos",Brazil:"Brasil",Denmark:"Dinamarca",Uruguay:"Uruguay","Saudi Arabia":"Arabia Saudí",Tunisia:"Túnez","United States":"EE. UU.",Canada:"Canadá",Croatia:"Croacia",Belgium:"Bélgica",Wales:"Gales","South Korea":"Corea del Sur",France:"Francia",Switzerland:"Suiza",Morocco:"Marruecos",Cameroon:"Camerún",Poland:"Polonia",Iran:"Irán",Japan:"Japón",Qatar:"Catar",Ecuador:"Ecuador",Argentina:"Argentina",Portugal:"Portugal",Senegal:"Senegal",Ghana:"Ghana",Australia:"Australia","Costa Rica":"Costa Rica"};
const es=t=>ES[t]||t;
const LABEL={Inswinging:"Inswinging (se cierra)",Outswinging:"Outswinging (se aleja)",Straight:"Straight (recto, n=20)","Sin técnica (raso/corto)":"Sin técnica (raso/corto)"};
let DATA=null;
function renderBars(){const key=document.querySelector('input[name="sp-cut"]:checked').value;
 const rows=DATA.corners[key].slice().sort((a,b)=>b.xg_per-a.xg_per);
 bars("#sp-bars",rows,"xg_per",v=>v.toFixed(3),r=>LABEL[r.group]||r.group,
   r=>`${r.n} córners · ${r.goals} goles · ${(100*r.with_shot_pct).toFixed(0)}% con tiro`);
 document.querySelector("#sp-note").textContent="xG por córner en ventana de 15 s (media del torneo: 0.0347; 569 córners, 14 goles).";}
function renderTable(rows){document.querySelector("#sp-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${es(r.team)}</td><td class="num">${r.corners}</td>
 <td class="num">${r.corner_xg_for.toFixed(2)}</td><td class="num">${r.corner_xg_per.toFixed(3)}</td>
 <td class="num">${r.corner_goals_for}</td><td class="num">${r.corner_xg_against.toFixed(2)}</td>
 <td class="num">${r.freekick_xg_for.toFixed(2)}</td>
 <td class="num">${(100*r.sp_share_pattern).toFixed(1)}%</td></tr>`).join("");}
fetch("../data/wc2022_set_pieces.json").then(r=>r.json()).then(d=>{DATA=d;renderBars();
 scatter("#sp-scatter","#sp-tooltip",d.teams,r=>r.corners,r=>r.corner_xg_for,{
  xLabel:"córners lanzados →",yLabel:"xG de córner (15 s)",
  label:r=>`${es(r.team)}: ${r.corners} córners, ${r.corner_xg_for} xG`,
  text:r=>["France","Argentina","Denmark","Switzerland","Mexico"].includes(r.team)?es(r.team):"",
  tip:r=>`<strong>${es(r.team)}</strong><br>${r.corners} córners · ${r.corner_xg_for} xG (${r.corner_xg_per}/córner)<br>${r.corner_goals_for} goles · cuota balón parado ${(100*r.sp_share_pattern).toFixed(1)}%`});
 sortable("#sp-table",d.teams,renderTable,"corner_xg_for");
 document.querySelectorAll('input[name="sp-cut"]').forEach(el=>el.addEventListener("change",renderBars));
}).catch(()=>{document.querySelector("#sp-note").textContent="No se pudieron cargar los datos.";});
