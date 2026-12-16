/* Fractions écrites « comme à la main » : a / b → fraction empilée (HTML et SVG).
   Laisse intacts les unités (mol/L, m/s²), les couples (CH₃COOH/CH₃COO⁻), les exposants (e^{−t/τ}).
   Écriture explicite possible : \frac{a}{b}. */
window.FRAC=window.FRAC||(()=>{
const OPC=/^[A-Za-z0-9À-ÖØ-öø-ÿΑ-Ωα-ωϑϕϵ′″°½¼¾²³¹⁰-⁹⁺⁻ⁿⁱᵃ-ᶻ₀-₉₊₋ₐ-ₜΔ∞πℓ√ħ∑∫⃗]$/;
const FUN=/^(ln|log|lg|exp|sin|cos|tan)$/;
/* --- découpage en atomes --- */
function atomsHTML(s){const A=[];let i=0;
  while(i<s.length){const c=s[i];
    if(c==='<'){
      const m=s.slice(i).match(/^<(sub|sup)\b[^>]*>[\s\S]*?<\/\1>/);
      if(m){A.push({s:m[0],k:m[1],t:m[0].replace(/<[^>]+>/g,'')});i+=m[0].length;continue}
      const o=s.slice(i).match(/^<span class="(v|nuc|fr|sq)"[^>]*>/);
      if(o){let d=0,j=i;const re=/<span\b[^>]*>|<\/span>/g;re.lastIndex=i;let mm;while((mm=re.exec(s))){d+=mm[0][1]==='/'?-1:1;if(!d){j=re.lastIndex;break}}
        if(j>i){const w=s.slice(i,j);A.push({s:w,k:o[1],t:w.replace(/<[^>]+>/g,'')});i=j;continue}}
      const t=s.slice(i).match(/^<[^>]*>/);if(t){A.push({s:t[0],k:'tag',t:''});i+=t[0].length;continue}}
    if(c==='&'){const e=s.slice(i).match(/^&(#?\w+);/);if(e){const n=e[1];A.push({s:e[0],k:'ch',c:n==='nbsp'||n==='#160'?' ':n==='lt'?'<':n==='gt'?'>':'&',t:n==='nbsp'?' ':''});i+=e[0].length;continue}}
    const cp=String.fromCodePoint(s.codePointAt(i));let w=cp;
    if(s[i+cp.length]==='⃗')w+='⃗';
    A.push({s:w,k:'ch',c:cp,t:w});i+=w.length}
  return A}
function groupQ(A){for(let i=A.length-2;i>=0;i--){const a=A[i],b=A[i+1];if(a.k==='ch'&&a.c==='√'&&b&&b.k==='ch'&&b.c==='('){const m=matchFwd(A,i+1);if(m<0)continue;const inner=A.slice(i+2,m);A.splice(i,m-i+1,{k:'Q',a:inner,s:'',t:'√'})}}return A}
function atomsTXT(s){const A=[];let i=0;
  while(i<s.length){const m=s.slice(i).match(/^[_^]\{[^}]*\}/);if(m){A.push({s:m[0],k:m[0][0]==='_'?'sub':'sup',t:m[0].slice(2,-1)});i+=m[0].length;continue}
    const cp=String.fromCodePoint(s.codePointAt(i));let w=cp;if(s[i+cp.length]==='⃗')w+='⃗';A.push({s:w,k:'ch',c:cp,t:w});i+=w.length}
  return A}
const isSp=a=>a&&a.k==='ch'&&(a.c===' '||a.c===' '||a.c===' ');
const isDig=a=>a&&a.k==='ch'&&/[0-9]/.test(a.c);
function opnd(A,j){const a=A[j];if(!a)return false;if(a.k==='sub'||a.k==='sup'||a.k==='v'||a.k==='nuc'||a.k==='fr'||a.k==='sq'||a.k==='F'||a.k==='Q')return true;if(a.k!=='ch')return false;
  if(a.c===',')return isDig(A[j-1])&&isDig(A[j+1]);if(a.c==='\u202F'||a.c==='\u00A0'||a.c===' ')return isDig(A[j-1])&&isDig(A[j+1])&&isDig(A[j+2])&&isDig(A[j+3])&&!isDig(A[j+4])&&!(A[j+4]&&A[j+4].k==='ch'&&A[j+4].c===',');return OPC.test(a.c)}
const OPEN='([',CLOSE=')]';
function matchBack(A,j){let d=0;for(let k=j;k>=0;k--){const a=A[k];if(a.k!=='ch')continue;if(CLOSE.includes(a.c))d++;else if(OPEN.includes(a.c)){d--;if(!d)return k}}return -1}
function matchFwd(A,j){let d=0;for(let k=j;k<A.length;k++){const a=A[k];if(a.k!=='ch')continue;if(OPEN.includes(a.c))d++;else if(CLOSE.includes(a.c)){d--;if(!d)return k}}return -1}
const txt=L=>L.map(a=>a.k==='F'?'#':a.t).join('');
const UNIT=/^\(?(?:(?:k|m|µ|μ|n|M|G|c|d|h)?(?:mol|g|m|s|J|W|L|V|K|Pa|N|C|A|Hz|eV|Wh|S|Ω|h|min|an|ans|j|jour|Bq|°C|T|t|lm|lx|cd|div|ua|UA|tr)(?:[²³23]|⁻¹|-1)?[·.]?)+\)?$/;
const EL=/^(?:\((?:[A-Z][a-z]{0,2}[₀-₉0-9]*)+\)[₀-₉0-9]*|[A-Z][a-z]{0,2}[₀-₉0-9]*)+(?:[⁰¹²³⁴-⁹0-9]*[⁺⁻+−-])?$/;
const SIMPLE=new Set(['O₂','H₂','I₂','Cl₂','Br₂','F₂','N₂','S','Fe','Cu','Zn','Ag','Al','Pb','Mg','Ni','Sn','Au','Pt','Na','Mn','Cr','Hg','Li','Ca','Co','O2','H2','I2','Cl2','Br2']);
function species(t){if(!EL.test(t))return false;if(/[⁺⁻+−-]$/.test(t))return true;if(SIMPLE.has(t))return true;return(t.match(/[A-Z]/g)||[]).length>=2||/^H?Ind$/.test(t)}
const WORDS=new Set(['et/ou','ou/et','oui/non','vrai/faux','and/or','acide/base','base/acide','Ox/Red','ox/red']);
function skip(L,R,spaced){const l=txt(L),r=txt(R);
  if(!spaced&&UNIT.test(l)&&UNIT.test(r))return true;
  if(L.every(x=>x.k==='ch')&&R.every(x=>x.k==='ch')&&!/[\[\]()]/.test(l+r)&&species(l)&&species(r))return true;
  if(WORDS.has(l+'/'+r))return true;
  if(/^(labs|outils|chapitres|ece|fonts|\.\.)$/.test(l))return true;
  if(!spaced&&/^[a-zà-ÿ]{3,}$/.test(l)&&UNIT.test(r))return true;
  if(L.every(x=>x.k==='ch')&&R.every(x=>x.k==='ch')&&/^[A-Za-zÀ-Ýà-ÿ][a-zà-ÿ]{3,}$/.test(l)&&/^[A-Za-zÀ-Ýà-ÿ][a-zà-ÿ]{3,}$/.test(r))return true;
  if(/^[a-z]1$/.test(l)&&r==='2')return true;
  return false}
/* remplace chaque « / » de premier niveau par un atome fraction {k:'F',n:[...],d:[...]} */
function fold(A){
  for(let i=0;i<A.length;i++){const a=A[i];if(a.k!=='ch'||a.c!=='/')continue;
    let j=i-1,spaced=false;while(isSp(A[j])){j--;spaced=true}
    let e=j;while(j>=0){const b=A[j];if(b.k==='ch'&&b.c==='|'&&j===e){let k=j-1;while(k>=0&&!(A[k].k==='ch'&&A[k].c==='|'))k--;if(k<0)break;j=k-1;continue}if(b.k==='ch'&&CLOSE.includes(b.c)){const k=matchBack(A,j);if(k<0)break;j=k-1;continue}if(opnd(A,j)){j--;continue}break}
    let ls=j+1;if(ls>e)continue;
    /* fonction devant : ln 2 / t½ */
    {let q=ls-1;if(isSp(A[q])){let w='',r=q-1;while(r>=0&&A[r].k==='ch'&&/[a-z]/.test(A[r].c)){w=A[r].c+w;r--}if(FUN.test(w)&&!(r>=0&&opnd(A,r)))ls=r+1}}
    let k=i+1;while(isSp(A[k])){k++;spaced=true}const rs=k;
    while(k<A.length){const b=A[k];if(b.k==='ch'&&OPEN.includes(b.c)){const m=matchFwd(A,k);if(m<0)break;k=m+1;continue}if(opnd(A,k)){k++;continue}break}
    if(FUN.test(txt(A.slice(rs,k)))&&isSp(A[k])&&opnd(A,k+1)){k++;while(k<A.length&&opnd(A,k))k++}
    const re=k-1;if(re<rs)continue;
    const L=A.slice(ls,e+1),R=A.slice(rs,re+1);
    if(skip(L,R,spaced))continue;
    {let q=ls-1;while(isSp(A[q])||A[q]&&A[q].k==='tag')q--;let w='';while(q>=0&&A[q].k==='ch'&&/[A-Za-zÀ-ÿ]/.test(A[q].c)){w=A[q].c+w;q--}
     let r2=re+1;while(isSp(A[r2]))r2++;let w2='';while(r2<A.length&&A[r2].k==='ch'&&/[A-Za-zÀ-ÿ]/.test(A[r2].c)){w2+=A[r2].c;r2++}
     if(/^\d+$/.test(txt(L).trim())&&/^(image|Image|images|vue|Vue|tir|Tir|tirs|essai|étape|Étape|etape|Etape|défis|Défis|défi|Défi|question|Question|mission|Mission|page|Page|essai|Essai|score|Score|note|Note|niveau|Niveau|série|Série)$/.test(w)||/^(critères|critère|défis|défi|points|point|bonnes|questions|réussis|réussies|étapes)$/.test(w2))continue}
    const strip=X=>{if(X.length>=2&&X[0].k==='ch'&&X[0].c==='('&&matchFwd(X,0)===X.length-1)return X.slice(1,-1);return X};
    A.splice(ls,re-ls+1,{k:'F',n:strip(L),d:strip(R)});i=ls}
  return A}
/* ---- sortie HTML ---- */
function outH(A){return A.map(a=>a.k==='F'?`<span class="fr"><span class="nu">${outH(a.n)}</span><span class="de">${outH(a.d)}</span></span>`:a.s).join('')}
const EXPL=/\\frac\{((?:[^{}]|\{[^{}]*\})*)\}\{((?:[^{}]|\{[^{}]*\})*)\}/g;
function html(s){if(s.indexOf('√(')>=0)s=sqH(s);if(s.indexOf('/')<0&&s.indexOf('\\frac')<0)return s;
  let o=s.replace(EXPL,(m,a,b)=>`<span class="fr"><span class="nu">${html(a)}</span><span class="de">${html(b)}</span></span>`);
  if(o.indexOf('/')<0)return o;
  return outH(fold(atomsHTML(o)))}
/* ---- sortie « parts » pour MK.R (SVG) ---- */
function outP(A){const P=[];let buf='';for(const a of A){if(a.k==='F'){if(buf)P.push(buf);buf='';P.push({f:[outP(a.n),outP(a.d)]})}else if(a.k==='Q'){if(buf)P.push(buf);buf='';P.push({q:outP(fold(a.a))})}else buf+=a.s}if(buf)P.push(buf);return P}
const SQS='<span class="sqs"><svg viewBox="0 0 12 24" preserveAspectRatio="none" aria-hidden="true"><path d="M.5 14.5L3.6 12.6L7 23L11.6 .8"/></svg></span>';
function sqH(s){let i;while((i=s.lastIndexOf('√('))>=0){let d=0,j=-1;for(let k=i+1;k<s.length;k++){if(s[k]==='(')d++;else if(s[k]===')'){d--;if(!d){j=k;break}}}if(j<0)break;const inner=s.slice(i+2,j);const ih=html(inner);s=s.slice(0,i)+`<span class="sq${ih.indexOf('class="fr"')>=0?' sqf':''}">${SQS}<span class="sqc">${ih}</span></span>`+s.slice(j+1)}return s}
function parts(s){s=String(s);if(s.indexOf('<')>=0||(s.indexOf('/')<0&&s.indexOf('\\frac')<0&&s.indexOf('√(')<0))return null;
  let A;const ex=[];let o=s.replace(EXPL,(m,a,b)=>{ex.push({k:'F',n:atomsTXT(a),d:atomsTXT(b)});return''});
  A=groupQ(atomsTXT(o).map(a=>a.c===''?ex.shift():a));A.forEach(a=>{if(a.k==='F'){a.n=fold(a.n);a.d=fold(a.d)}});
  A=fold(A);if(!A.some(a=>a.k==='F'||a.k==='Q'))return null;return outP(A)}
return{html,parts,_fold:fold,_atomsTXT:atomsTXT}})();
