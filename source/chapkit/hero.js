/* illustration : une scène animée par thème */
const svg=document.getElementById('heroSvg');let t0=performance.now();
const P=(x,y,w,h,c,lab)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="18" style="fill:color-mix(in srgb,var(${c}) 12%,var(--card));stroke:color-mix(in srgb,var(${c}) 35%,var(--line));stroke-width:1.5"/><text x="${x+14}" y="${y+h-12}" style="font:700 12px Arial,'Helvetica Neue',Helvetica,sans-serif;fill:var(${c})">${lab}</text>`;
function matiere(t){/* erlenmeyer qui bouillonne + molécule */
 let s=P(4,4,242,192,'--matiere','Matière');const x=80,b=160;
 s+=`<clipPath id="hm"><path d="M${x-12} 58v32l-40 62q-4 8 6 8h92q10 0 6-8l-40-62V58z"/></clipPath><g clip-path="url(#hm)"><rect x="${x-60}" y="${118+4*Math.sin(t*2)}" width="120" height="60" style="fill:var(--matiere);opacity:.75"/>`;
 for(let k=0;k<5;k++){const yy=160-((t*40+k*23)%55);s+=`<circle cx="${x-28+k*14}" cy="${yy}" r="${2+k%3}" style="fill:#fff;opacity:.7"/>`}
 s+=`</g><path d="M${x-12} 58v32l-40 62q-4 8 6 8h92q10 0 6-8l-40-62V58M${x-18} 58h36" style="fill:none;stroke:var(--ink);stroke-width:2.5;stroke-linejoin:round"/>`;
 const cx=180,cy=90,a=t*.8;const at=(r,ang)=>[cx+r*Math.cos(ang),cy+r*Math.sin(ang)*.6];
 const H=[at(34,a),at(34,a+2.1),at(34,a+4.2)];
 H.forEach(([hx,hy])=>{s+=`<line x1="${cx}" y1="${cy}" x2="${hx}" y2="${hy}" style="stroke:var(--ink);stroke-width:3"/>`});
 s+=`<circle cx="${cx}" cy="${cy}" r="16" style="fill:var(--matiere)"/>`;H.forEach(([hx,hy])=>{s+=`<circle cx="${hx}" cy="${hy}" r="9" style="fill:var(--card);stroke:var(--ink);stroke-width:2"/>`});
 return s}
function mouvement(t){/* soleil, planète sur ellipse (Kepler), lune */
 let s=P(254,4,242,192,'--mouvement','Mouvement');const cx=360,cy=96,A=90,B=58,c=Math.sqrt(A*A-B*B);
 s+=`<ellipse cx="${cx}" cy="${cy}" rx="${A}" ry="${B}" style="fill:none;stroke:var(--mouvement);stroke-width:1.5;stroke-dasharray:4 5;opacity:.6"/>`;
 const sx=cx+c,sy=cy;for(let k=0;k<8;k++){const g=k*Math.PI/4+t*.3;s+=`<line x1="${sx+20*Math.cos(g)}" y1="${sy+20*Math.sin(g)}" x2="${sx+27*Math.cos(g)}" y2="${sy+27*Math.sin(g)}" style="stroke:#e89a1c;stroke-width:3;stroke-linecap:round"/>`}
 s+=`<circle cx="${sx}" cy="${sy}" r="15" style="fill:#f2b632"/>`;
 /* anomalie excentrique approchée : plus rapide près du Soleil */
 let M=t*.9,E=M;for(let i=0;i<12;i++)E=M+(c/A)*Math.sin(E); const ex=cx+A*Math.cos(E),ey=cy+B*Math.sin(E);
 s+=`<line x1="${sx}" y1="${sy}" x2="${ex}" y2="${ey}" style="stroke:var(--mouvement);stroke-width:1;opacity:.4"/><circle cx="${ex}" cy="${ey}" r="10" style="fill:var(--mouvement)"/>`;
 const mx=ex+18*Math.cos(t*4),my=ey+18*Math.sin(t*4)*.7;s+=`<circle cx="${mx}" cy="${my}" r="4" style="fill:var(--mut)"/>`;
 for(let k=0;k<14;k++){const xx=270+((k*67)%220),yy=18+((k*41)%150);s+=`<circle cx="${xx}" cy="${yy}" r="1.3" style="fill:var(--mut);opacity:${.3+.3*Math.sin(t*2+k)}"/>`}
 return s}
function energie(t){/* pile, ampoule qui s’allume, électrons qui circulent, éclairs de lumière */
 let s=P(4,204,242,192,'--energie','Énergie');const on=.6+.4*Math.sin(t*1.5);

 s+=`<path d="M40 350V250h170v100z" style="fill:none;stroke:var(--ink);stroke-width:2.5"/>`;
 s+=`<rect x="26" y="285" width="28" height="40" rx="4" style="fill:var(--card);stroke:var(--ink);stroke-width:2.5"/><rect x="34" y="279" width="12" height="6" style="fill:var(--ink)"/><text x="40" y="310" text-anchor="middle" style="font:700 13px sans-serif;fill:var(--ink)">+</text>`;
 s+=`<circle cx="125" cy="236" r="${24+on*8}" style="fill:#f2b632;opacity:${on*.25}"/>`;
 for(let k=0;k<10;k++){const g=k*Math.PI/5;s+=`<line x1="${125+27*Math.cos(g)}" y1="${232+27*Math.sin(g)}" x2="${125+(33+on*4)*Math.cos(g)}" y2="${232+(33+on*4)*Math.sin(g)}" style="stroke:#e89a1c;stroke-width:2.5;stroke-linecap:round;opacity:${on}"/>`}
 s+=`<path d="M112 250v-6a18 18 0 1 1 26 0v6z" style="fill:color-mix(in srgb,#f2b632 ${Math.round(on*100)}%,var(--card));stroke:var(--ink);stroke-width:2.5"/><rect x="113" y="250" width="24" height="10" rx="2" style="fill:var(--mut)"/>`;
 const L=440;for(let k=0;k<12;k++){let d=((k/12)*L+t*45)%L;const seg=[[40,350,40,250,100],[40,250,210,250,170],[210,250,210,350,100],[210,350,40,350,170]];for(const[a,b,c2,e,l]of seg){if(d<=l){const f=d/l;s+=`<circle cx="${a+(c2-a)*f}" cy="${b+(e-b)*f}" r="3.5" style="fill:var(--energie)"/>`;break}d-=l}}
 return s}
function ondes(t){/* onde progressive + ronds dans l’eau */
 let s=P(254,204,242,192,'--ondes','Ondes');let d='';
 for(let x=0;x<=200;x+=4){const y=260+18*Math.sin(x/16-t*3);d+=(x?'L':'M')+(274+x)+' '+y}
 s+=`<path d="${d}" style="fill:none;stroke:var(--ondes);stroke-width:3"/>`;
s+=`<circle cx="${274+100}" cy="${260+18*Math.sin(100/16-t*3)}" r="5" style="fill:var(--ink)"/>`;
 for(let k=0;k<4;k++){const r=((t*22+k*22)%88);s+=`<ellipse cx="375" cy="335" rx="${r}" ry="${r*.32}" style="fill:none;stroke:var(--ondes);stroke-width:2;opacity:${Math.max(0,1-r/88)}"/>`}
 s+=`<circle cx="375" cy="${335-6*Math.abs(Math.sin(t*2))}" r="4" style="fill:var(--ondes)"/>`;
 return s}
function draw(now){const t=(now-t0)/1000;const elec=document.body.classList.contains('bts');const vb=elec?'0 200 500 200':'0 0 500 400';if(svg.getAttribute('viewBox')!==vb)svg.setAttribute('viewBox',vb);svg.innerHTML=elec?energie(t)+ondes(t):matiere(t)+mouvement(t)+energie(t)+ondes(t);
 if(!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches))requestAnimationFrame(draw)}
requestAnimationFrame(draw);
