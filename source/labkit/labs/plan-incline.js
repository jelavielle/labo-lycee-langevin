{
const {fr,sig,linfit}=Lab;const g=Mech.g,L=1.6,TAU=.1;
const S={al:10,m:.2,f:0,run:false,t:0,x:0,v:0,pts:[],gm:'v'};
const acc=()=>g*Math.sin(S.al*Math.PI/180)-S.f/S.m;
function reset(){S.run=false;S.t=0;S.x=0;S.v=0;S.pts=[[0,0]];C.api&&C.api.clearCur()}
const vp=()=>{const P=S.pts,o=[];for(let i=1;i<P.length-1;i++)o.push([P[i][0],(P[i+1][1]-P[i-1][1])/(2*TAU)]);return o};
const C={id:'plan-incline',kicker:'Terminale spécialité · Forces et champ uniforme · Deuxième loi de Newton',
title:'Labo : mobile sur un plan incliné',
lead:'Un mobile glisse sur un banc à coussin d’air incliné. Mesure son accélération, compare-la à la prévision de la deuxième loi de Newton, puis ajoute des frottements.',
legend:'Banc de 1,60 m. Le mobile est lâché sans vitesse initiale ; ses positions sont enregistrées toutes les 100 ms (repères sur le banc).',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Banc incliné et mobile qui descend, avec repères de positions et vecteurs forces',svg:`<g id="bank"></g><g id="marks"></g><g id="mob"></g><g id="fv"></g><text id="ang" class="sm"></text>`,
  init(s){this.s=s},update(dt){const s=this.s;if(S.run){let h=dt;while(h>0){const d=Math.min(h,.002);S.v+=acc()*d;S.v=Math.max(0,S.v);S.x+=S.v*d;S.t+=d;h-=d;if(S.t+1e-9>=S.pts.length*TAU&&S.x<=L)S.pts.push([+(S.pts.length*TAU).toFixed(2),S.x+Chem.noise(.0008)]);if(S.x>=L){S.run=false;break}}}
    const al=S.al*Math.PI/180,x0=60,y0=110,sc=270,ca=Math.cos(al),sa=Math.sin(al),P=d=>[x0+d*sc*ca,y0+d*sc*sa];
    const e=P(L+.05);s.querySelector('#bank').innerHTML=`<path d="M${x0-10} ${y0+8}L${e[0]} ${e[1]+8}L${e[0]} 380L${x0-10} 380z" style="fill:var(--soft);stroke:var(--line)"/><line x1="${x0-10}" y1="${y0+6}" x2="${e[0]}" y2="${e[1]+6}" class="w" style="stroke-width:4"/><line x1="${x0-10}" y1="380" x2="520" y2="380" class="w" style="stroke-width:1.5"/><g transform="translate(${x0},${y0-30}) rotate(${S.al})">${Mech.rep(0,0,{lx:sc*L+20,ly:60})}</g>`;
    s.querySelector('#marks').innerHTML=S.pts.map(p=>{const q=P(p[1]);return `<line x1="${q[0]+sa*14}" y1="${q[1]-ca*14+6}" x2="${q[0]+sa*24}" y2="${q[1]-ca*24+6}" style="stroke:var(--ink);stroke-width:1.5"/>`}).join('');
    const q=P(Math.min(S.x,L));s.querySelector('#mob').innerHTML=`<g transform="translate(${q[0]},${q[1]}) rotate(${S.al})"><rect x="-22" y="-16" width="44" height="22" rx="4" class="w" style="fill:var(--bg)"/><circle cx="0" cy="-5" r="2.5" class="dot"/></g>`;
    const c=[q[0]+sa*5,q[1]-ca*5];let f=Mech.arrow(c[0],c[1],c[0],c[1]+S.m*g*30,2)+`<text x="${c[0]+6}" y="${c[1]+S.m*g*30}" class="sm">P</text>`+Mech.arrow(c[0],c[1],c[0]-sa*S.m*g*ca*30,c[1]-ca*S.m*g*ca*30,2)+`<text x="${c[0]-sa*S.m*g*ca*30-16}" y="${c[1]-ca*S.m*g*ca*30}" class="sm">R</text>`;
    if(S.f>0)f+=Mech.arrow(c[0],c[1],c[0]-ca*S.f*30*4,c[1]-sa*S.f*30*4,2,true)+`<text x="${c[0]-ca*S.f*120-12}" y="${c[1]-sa*S.f*120-6}" class="sm">f</text>`;
    s.querySelector('#fv').innerHTML=C.api.tool('tF')?f:'';const t=s.querySelector('#ang');t.setAttribute('x',x0+40);t.setAttribute('y',y0+40);t.textContent='α = '+S.al+'°'}},
meters:[{label:'Temps t',fn:()=>fr(S.t,2)+' s'},{label:'Position x',fn:()=>fr(Math.min(S.x,L),3)+' m'},{label:'Vitesse v',fn:()=>fr(S.v,2)+' m/s'},{label:'Points enregistrés',fn:()=>String(S.pts.length)}],
graph:{get xl(){return 't (s)'},get yl(){return S.gm==='x'?'x (m)':'v (m/s)'},xs:'t',xu:'s',get ys(){return S.gm},get yu(){return S.gm==='x'?'m':'m/s'},
  series:()=>{const p=S.gm==='x'?S.pts:vp(),s=[{pts:p.length?p:[[0,NaN]],mode:'dots'}];if(C.api.tool('tFit')&&S.gm==='v'&&p.length>2){const f=linfit(p),x=p[p.length-1][0];s.push({pts:[[0,f.b],[x,f.a*x+f.b]],light:true,cursor:false})}return s},
  tools:[{id:'tFit',label:'Modéliser v(t) par une droite'},{id:'tF',label:'Afficher les forces'}],info:()=>{const p=vp();if(!C.api.tool('tFit')||S.gm!=='v'||p.length<3)return'';const f=linfit(p);return'v = '+fr(f.a,3)+' × t '+(f.b<0?'− ':'+ ')+fr(Math.abs(f.b),3)+'   →   a = '+fr(f.a,2)+' m/s²'}},
note:{cols:['α (°)','m (kg)','f (N)','a mesurée (m/s²)'],label:'Noter l’accélération mesurée',row:()=>{const p=vp();if(p.length<3)return'Lâche d’abord le mobile.';return[String(S.al),fr(S.m,2),fr(S.f,2),fr(linfit(p).a,2)]}},
controls:[
 {legend:'Réglages',items:[{type:'slider',id:'sA',label:'Inclinaison α',min:2,max:30,step:1,value:10,fmt:v=>v+'°',on:v=>{S.al=v;reset()}},{type:'slider',id:'sM',label:'Masse du mobile m',min:.1,max:.5,step:.05,value:.2,fmt:v=>fr(v,2)+' kg',on:v=>{S.m=v;reset()}},{type:'slider',id:'sF',label:'Frottements f',min:0,max:.2,step:.01,value:0,fmt:v=>v?fr(v,2)+' N':'aucun (coussin d’air)',on:v=>{S.f=v;reset()}}]},
 {legend:'Expérience',items:[{id:'bGo',label:'Lâcher le mobile',on:()=>{reset();S.run=acc()>0;if(acc()<=0)C.api.readout('Les frottements empêchent le mobile de démarrer.')}},{id:'bRe',label:'Remonter le mobile',ghost:true,on:reset},{type:'radio',id:'gm',value:'v',opts:[['x','x(t)'],['v','v(t)']],on:v=>{S.gm=v;C.api.clearCur()}}]},
 {legend:'Prévision',items:[{type:'html',html:'<p class="info">Deuxième loi de Newton, projetée sur l’axe du banc :</p><p class="info"><b>m a = m g sin α − f</b></p><p class="info">g = 9,81 m/s²</p>'}]}],
idea:`<div class="card"><h3>Le bilan des forces</h3><p>Le poids P⃗, la réaction R⃗ du banc (perpendiculaire sans frottement) et éventuellement une force de frottement f⃗ opposée au mouvement.</p></div>
<div class="card"><h3>La deuxième loi de Newton</h3><p class="f">Σ F⃗ = m a⃗</p><p>Sur l’axe du banc : m a = m g sin α − f.</p><p>Sans frottement : a = g sin α, indépendante de la masse.</p></div>
<div class="card"><h3>Mouvement uniformément accéléré</h3><p class="f">v(t) = a t</p><p class="f">x(t) = ½ a t²</p><p class="small">v(t) est une droite dont la pente est a.</p></div>`,
obs:['Sans frottement, changer la masse ne change pas l’accélération.','Plus l’inclinaison est grande, plus l’accélération est grande.','Avec frottements, l’accélération diminue d’autant plus que la masse est faible.','Les repères sur le banc s’écartent de plus en plus : le mouvement est accéléré.'],
defis:[
 {q:'Sans frottement, avec α = 10°, mesure l’accélération du mobile.',u:'m/s²',a:1.70,tol:.03,h:'Lâche le mobile, passe en v(t) et modélise par une droite : la pente est a.'},
 {q:'Quelle valeur de g peux-tu en déduire ?',u:'m/s²',a:9.81,tol:.03,h:'g = a / sin α.'},
 {q:'Quelle est la vitesse du mobile après 1,00 m de descente ?',u:'m/s',a:1.84,tol:.03,h:'v² = 2 a d, ou lis la vitesse quand x = 1,00 m.'},
 {q:'Sans frottement, si on double la masse, l’accélération…',ch:['double','est divisée par deux','ne change pas'],a:2,h:'a = g sin α : la masse n’apparaît pas. Vérifie-le.'},
 {q:'Avec α = 10°, m = 0,20 kg et f = 0,05 N, quelle accélération mesures-tu ?',u:'m/s²',a:1.45,tol:.04,h:'a = g sin α − f/m.'}],
init(){reset()},
cr:{obj:'Ex. : vérifier la deuxième loi de Newton sur un plan incliné.',prot:'Réglage de α, lâcher sans vitesse initiale, enregistrement, exploitation de v(t).',exp:'Valeur de a mesurée et prévue, influence de m, de α et des frottements.',conc:'La deuxième loi de Newton est-elle vérifiée ? Valeur de g obtenue.'}};
window.LABCFG=C;
}
