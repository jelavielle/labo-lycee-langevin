{
const L=window.LAB,v=document.getElementById('view');
v.style.aspectRatio='540/340';
const PL=[405,415,425,435,445,455,465,475];
v.innerHTML=`<svg viewBox="0 0 540 340" role="img" aria-label="Schéma du circuit : générateur E, interrupteur K à deux positions, résistance R, ampèremètre, condensateur C et voltmètre">
<defs><marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" style="fill:var(--ink)"/></marker></defs>
<path class="w" d="M80 290V185M80 165V60H150M150 120V290M200 60H250M320 60H364M396 60H440V150M440 190V290H80"/>
<path class="w" d="M440 105H515V154M515 186V235H440" style="stroke-width:1.8"/>
<line x1="56" y1="165" x2="104" y2="165" class="w"/><line x1="68" y1="185" x2="92" y2="185" class="w" style="stroke-width:7;stroke-linecap:butt"/>
<text x="30" y="181" class="lb">E</text><text x="108" y="160" class="sm">+</text>
<rect x="250" y="49" width="70" height="22" rx="2" class="w" style="fill:var(--bg)"/><text x="278" y="38" class="lb">R</text>
<circle cx="380" cy="60" r="16" class="w" style="fill:var(--bg)"/><text x="380" y="66" text-anchor="middle" class="sm">A</text>
<circle cx="515" cy="170" r="16" class="w" style="fill:var(--bg);stroke-width:1.8"/><text x="515" y="176" text-anchor="middle" class="sm">V</text>
<line x1="395" y1="150" x2="485" y2="150" class="w" style="stroke-width:5;stroke-linecap:butt"/>
<line x1="395" y1="190" x2="485" y2="190" class="w" style="stroke-width:5;stroke-linecap:butt"/>
<text x="452" y="222" class="lb">C</text>
<line x1="378" y1="194" x2="378" y2="148" class="w" style="stroke-width:1.8" marker-end="url(#ar)"/><text x="336" y="177" class="sm">u<tspan dy="4" font-size="11">C</tspan></text>
<line x1="212" y1="44" x2="240" y2="44" class="w" style="stroke-width:1.8" marker-end="url(#ar)"/><text x="220" y="36" class="sm">i</text>
<circle cx="150" cy="290" r="4" class="dot"/><circle cx="440" cy="105" r="3.5" class="dot"/><circle cx="440" cy="235" r="3.5" class="dot"/>
<g id="qs"></g><g id="el"></g>
<line id="lev" x1="200" y1="60" x2="165" y2="24" class="w" style="stroke-width:4"/>
<circle cx="150" cy="60" r="5" class="ct"/><circle cx="150" cy="120" r="5" class="ct"/><circle cx="200" cy="60" r="5" class="ct"/>
<text x="140" y="48" class="sm">1</text><text x="128" y="126" class="sm">2</text><text x="206" y="94" class="lb">K</text>
<rect id="khit" x="130" y="14" width="85" height="120" fill="transparent" style="cursor:pointer"><title>Cliquer pour basculer l’interrupteur</title></rect>
</svg>`;
const el=v.querySelector('#el'),qs=v.querySelector('#qs'),lev=v.querySelector('#lev');
const N=36;el.innerHTML=Array.from({length:N},()=>'<circle r="3.3" class="dot"/>').join('');
const dots=[...el.children];
const PC=L.mkPath([[80,290],[80,60],[150,60],[200,60],[440,60],[440,150],[440,190],[440,290],[80,290]]),GC=5;
const PD=L.mkPath([[150,290],[150,120],[200,60],[440,60],[440,150],[440,190],[440,290],[150,290]]),GD=4;
v.querySelector('#khit').onclick=()=>L.cycle();
let ph=0,nq=-1,lx=165,ly=24;
const LV={ouvert:[165,24],charge:[150,60],decharge:[150,120]};
L.view={frame(dr){
  const S=L.S,dch=S.pos==='decharge',P=dch?PD:PC,G=dch?GD:GC;
  const norm=L.iNow()*L.R()/12;ph-=norm*260*dr;
  for(let k=0;k<N;k++){const a=L.at(P,ph+k*P.L/N),c=dots[k];c.setAttribute('cx',a.p[0].toFixed(1));c.setAttribute('cy',a.p[1].toFixed(1));c.style.display=a.seg===G?'none':''}
  const n=Math.round(Math.max(0,Math.min(1,L.uNow()/12))*8);
  if(n!==nq){nq=n;let h='';for(let k=0;k<n;k++){h+=`<text x="${PL[k]}" y="166" text-anchor="middle" class="sm">+</text><text x="${PL[k]}" y="184" text-anchor="middle" class="sm">−</text>`}qs.innerHTML=h}
  const t=LV[S.pos],f=Math.min(1,dr*14);lx+=(t[0]-lx)*f;ly+=(t[1]-ly)*f;lev.setAttribute('x2',lx.toFixed(1));lev.setAttribute('y2',ly.toFixed(1));
}};
}
