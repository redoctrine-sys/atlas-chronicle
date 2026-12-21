// v18-hybrid vector layer: d3-shape geometry + SVG, rasterised with resvg-js. Palette/positions come from vec.json (exported by the Python builder).
import fs from 'node:fs'; import path from 'node:path';
import * as d3 from 'd3-shape'; import { geoMercatorRaw } from 'd3-geo'; import { Resvg } from '@resvg/resvg-js';
const [,, vecPath, outDir, mode='frames'] = process.argv;
const V = JSON.parse(fs.readFileSync(vecPath,'utf8')); fs.mkdirSync(outDir,{recursive:true});
const ease = x => { const q=Math.min(Math.max(x,0),1); return q*q*(3-2*q); };
const rgb = c => `rgb(${c[0]},${c[1]},${c[2]})`;
const fontFiles = ['Alegreya-Bold.ttf','Alegreya-Regular.ttf','Alegreya-Italic.ttf'].map(f=>path.join(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/,'$1')),'fonts',f));
const T = V.timing, P = V.palette, S = V.S;
// ---- d3-geo projection check: web-mercator is affine in raw-mercator space -> fit from 2 pts, test the others
const raw = V.proj_check.map(p => { const [mx,my]=geoMercatorRaw(p.lon*Math.PI/180,p.lat*Math.PI/180); return {mx,my:-my,x:p.x,y:p.y}; });
const ax=(raw[1].x-raw[0].x)/(raw[1].mx-raw[0].mx), bx=raw[0].x-ax*raw[0].mx, ay=(raw[1].y-raw[0].y)/(raw[1].my-raw[0].my), by=raw[0].y-ay*raw[0].my;
const projErr = Math.max(...raw.slice(2).map(r=>Math.hypot(ax*r.mx+bx-r.x, ay*r.my+by-r.y)));
// ---- helpers
const lineClosed = d3.line().curve(d3.curveLinearClosed), lineOpen = d3.line().curve(d3.curveCatmullRom.alpha(0.5));
function arrowSvg(A, p, fadeOut){
  const pts=A.pts, n=pts.length; const m=Math.max(Math.floor(n*p),3), full=p>=0.999, cut=full?Math.max(Math.floor(m*0.88),2):Math.max(m-1,2);
  const seg=pts.slice(0,m); const nr=seg.map((q,i)=>{const a=seg[Math.max(i-1,0)],b=seg[Math.min(i+1,m-1)];const dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1;return [-dy/l,dx/l];});
  const w=i=>A.w0+(A.w1-A.w0)*i/(n-1); const L=[],R=[];
  for(let i=0;i<cut;i++){L.push([seg[i][0]+nr[i][0]*w(i)/2,seg[i][1]+nr[i][1]*w(i)/2]);R.push([seg[i][0]-nr[i][0]*w(i)/2,seg[i][1]-nr[i][1]*w(i)/2]);}
  let poly=[...L]; if(full){const b=seg[cut],nn=nr[cut],tip=seg[m-1];poly.push([b[0]+nn[0]*A.head/2,b[1]+nn[1]*A.head/2],tip,[b[0]-nn[0]*A.head/2,b[1]-nn[1]*A.head/2]);} poly.push(...R.reverse());
  const len=pts.reduce((s,q,i)=>i?s+Math.hypot(q[0]-pts[i-1][0],q[1]-pts[i-1][1]):0,0); const f0=pts[0], fi=Math.min(Math.floor(n*0.45),n-1), f1=pts[fi];
  const id='g_'+A.id;
  let s=`<defs><linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${f0[0]}" y1="${f0[1]}" x2="${f1[0]}" y2="${f1[1]}"><stop offset="0" stop-color="${rgb(A.fill)}" stop-opacity="0.08"/><stop offset="1" stop-color="${rgb(A.fill)}" stop-opacity="1"/></linearGradient><linearGradient id="${id}s" gradientUnits="userSpaceOnUse" x1="${f0[0]}" y1="${f0[1]}" x2="${f1[0]}" y2="${f1[1]}"><stop offset="0" stop-color="${rgb(A.edge)}" stop-opacity="0"/><stop offset="1" stop-color="${rgb(A.edge)}" stop-opacity="0.9"/></linearGradient></defs>`;
  s+=`<g opacity="${fadeOut.toFixed(3)}"><path d="${lineClosed(poly)}" fill="url(#${id})" stroke="url(#${id}s)" stroke-width="${1.6*S}" stroke-linejoin="round"/>`;
  if(full){const l=A.label; s+=`<text transform="translate(${l.x} ${l.y}) rotate(${l.angle})" text-anchor="middle" dominant-baseline="central" font-family="Alegreya" font-weight="bold" font-size="${l.size}" fill="${rgb(l.fill)}" stroke="${rgb(P.PAPERC)}" stroke-width="${4*S/2*2}" stroke-opacity="0.94" paint-order="stroke" stroke-linejoin="round">${l.text}</text>`;}
  return s+'</g>';
}
function interp(samples,t){ if(t<=samples[0].t) return samples[0]; const last=samples[samples.length-1]; if(t>=last.t) return last;
  let i=0; while(samples[i+1].t<t) i++; const a=samples[i],b=samples[i+1],u=(t-a.t)/(b.t-a.t); let da=b.a-a.a; da=Math.atan2(Math.sin(da),Math.cos(da)); return {x:a.x+(b.x-a.x)*u,y:a.y+(b.y-a.y)*u,a:a.a+da*u}; }
function platoonSvg(pl,t,still){
  let x,y,a,brk=0; if(pl.side==='red'){x=pl.static.x;y=pl.static.y;a=pl.static.a; brk=still?0:ease((t-T.brk0)/(T.brk1-T.brk0));} else {const p=interp(pl.samples,still?3.0:t);x=p.x;y=p.y;a=p.a;}
  const c=Math.cos(a),s=Math.sin(a); let out='';
  pl.squares.forEach((q,i)=>{ let px=x+q[0]*c-q[1]*s, py=y+q[0]*s+q[1]*c, rot=a, al=1;
    if(brk>0){const sc=pl.scatter[i]; px+=sc.dx*brk; py+=sc.dy*brk; rot=a+sc.rot*brk; al=1-0.45*brk;}
    out+=`<rect x="${(-pl.w/2).toFixed(1)}" y="${(-pl.h/2).toFixed(1)}" width="${pl.w.toFixed(1)}" height="${pl.h.toFixed(1)}" transform="translate(${px.toFixed(1)} ${py.toFixed(1)}) rotate(${(rot*180/Math.PI).toFixed(2)})" fill="${rgb(pl.fill)}" stroke="${rgb(pl.edge)}" stroke-width="1.2" fill-opacity="${al.toFixed(2)}" stroke-opacity="${al.toFixed(2)}"/>`; });
  return out;
}
function buildSvg(t,still=false){
  let s=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${V.W} ${V.H}" width="${V.W}" height="${V.H}">`;
  s+=`<g>${V.trees_svg}</g><g opacity="0.5">${V.hm_svg}</g>`;
  for(const b of V.border) s+=`<path d="${lineOpen(b)}" fill="none" stroke="rgb(128,38,48)" stroke-opacity="0.82" stroke-width="${2*S}" stroke-dasharray="${12*S} ${9*S}" stroke-linecap="butt"/>`;
  for(const l of V.labels) s+=`<text x="${l.x.toFixed(1)}" y="${l.y.toFixed(1)}" text-anchor="middle" dominant-baseline="central" font-family="Alegreya" font-weight="${l.bold?'bold':'normal'}" font-style="${l.italic?'italic':'normal'}" font-size="${l.size}" letter-spacing="${l.tracking}" fill="${rgb(l.fill)}" stroke="${rgb(l.halo)}" stroke-opacity="0.92" stroke-width="${2*l.halo_w}" paint-order="stroke" stroke-linejoin="round">${l.text}</text>`;
  for(const pl of V.platoons) if(pl.side==='red') s+=platoonSvg(pl,t,still);
  for(const pl of V.platoons) if(pl.side==='blue') s+=platoonSvg(pl,t,still);
  if(still||t>=T.X0){const k=still?1:ease((t-T.X0)/(T.X1-T.X0)), r=V.contact.r*Math.max(k,0.05), cx=V.contact.x, cy=V.contact.y;
    s+=`<g stroke="rgb(176,38,42)" fill="none"><circle cx="${cx}" cy="${cy}" r="${r*1.05}" stroke-width="${1.6*S/2*2}"/><path d="M${cx-r*.55},${cy-r*.55}L${cx+r*.55},${cy+r*.55}M${cx+r*.55},${cy-r*.55}L${cx-r*.55},${cy+r*.55}" stroke-width="${6.5*S}" stroke-linecap="butt"/></g>`;}
  if(still||t>=T.hq_t){const q=V.hq; s+=`<g stroke="${rgb(P.BLUEE)}" fill="${rgb(P.BLUE2)}"><line x1="${q.x}" y1="${q.y}" x2="${q.x}" y2="${q.y-q.sz*2.2}" stroke-width="${Math.max(2,q.sz/6)}"/><polygon points="${q.x},${q.y-q.sz*2.2} ${q.x+q.sz*1.5},${q.y-q.sz*1.8} ${q.x},${q.y-q.sz*1.35}" stroke-width="1.5"/><circle cx="${q.x}" cy="${q.y}" r="${q.sz*.22}" fill="${rgb(P.BLUEE)}"/></g>`;}
  const fade=still?1:1-ease((t-T.fade1+(T.fade1-T.fade0))/(T.fade1-T.fade0));
  for(const A of V.arrows){const p=still?1:ease((t-A.t0)/(A.t1-A.t0)); if(p>0.02) s+=arrowSvg(A,Math.min(p,1),fade);}
  return s+'</svg>';
}
function render(svg,width){ const r=new Resvg(svg,{fitTo:{mode:'width',value:width},font:{fontFiles,loadSystemFonts:false,defaultFontFamily:'Alegreya'},background:'rgba(0,0,0,0)'}); return r.render().asPng(); }
const KEYS={war_keyframe_1_arrow:0.95,war_keyframe_2_contact:3.45,war_keyframe_3_break:5.4};
const timing={projection_check_max_err_px:projErr};
if(mode==='stills'||mode==='all'){
  for(const [k,t] of Object.entries(KEYS)){ const t0=performance.now(); fs.writeFileSync(path.join(outDir,k+'.png'),render(buildSvg(t),V.MW)); timing['still_'+k+'_ms']=+(performance.now()-t0).toFixed(1); }
  fs.writeFileSync(path.join(outDir,'war_still.png'),render(buildSvg(3.2,true),V.MW));
  fs.writeFileSync(path.join(outDir,'war_still_hires.png'),render(buildSvg(3.2,true),V.MW*3));      // 3x for sharpness crops
}
if(mode==='frames'||mode==='all'){
  const N=Math.round(T.fps*T.dur), ms=[]; const fd=path.join(outDir,'frames'); fs.rmSync(fd,{recursive:true,force:true}); fs.mkdirSync(fd,{recursive:true});
  for(let n=0;n<N;n++){const t0=performance.now(); const png=render(buildSvg(n/T.fps),V.MW); ms.push(performance.now()-t0); fs.writeFileSync(path.join(fd,`v${String(n).padStart(4,'0')}.png`),png);}
  timing.frames=N; timing.vector_ms_per_frame_mean=+(ms.reduce((a,b)=>a+b,0)/N).toFixed(1); timing.vector_ms_per_frame_max=+Math.max(...ms).toFixed(1);
}
fs.writeFileSync(path.join(outDir,'timing.json'),JSON.stringify(timing,null,1)); console.log(JSON.stringify(timing));
