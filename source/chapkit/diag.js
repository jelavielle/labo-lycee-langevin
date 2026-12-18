/* Diagnostic des erreurs classiques sur une réponse numérique : v (élève) comparée à A (attendu) */
window.DIAG=(v,A,S={})=>{if(!isFinite(v)||!isFinite(A)||A===0||v===0)return null;const tol=Math.max(.015,(S.tol||.02)*1.5);const near=(x,y)=>Math.abs(x-y)<=tol*Math.abs(y);
  const u=String(typeof S.u==='function'?'':S.u||'');const big=x=>x>1?'trop grande':'trop petite';
  if(near(v,-A))return 'Attention au <b>signe</b> : ta valeur a la bonne taille, mais le signe opposé (travail résistant ? énergie libérée ? sens du vecteur ?).';
  {const r=Math.abs(v/A);if(Math.abs(r-9.81)<.1||Math.abs(1/r-9.81)<.1)return 'Ta réponse est environ <b>10 fois '+big(r)+'</b> : as-tu oublié g (ou l’as-tu mis en trop) ? Masse en kg et poids en N, ce n’est pas pareil.'}
  for(const s of[1,-1])for(let k=-12;k<=12;k++){if(!k)continue;if(!near(v,s*A*10**k))continue;const n=Math.abs(k),f=n===3?'1 000':n===6?'un million de':n===2?'100':n===1?'10':'10'+String(n).replace(/\d/g,c=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[c]);
    const why=n===3?'une conversion oubliée ? (g ↔ kg, mL ↔ L, ms ↔ s, mA ↔ A, kJ ↔ J, km ↔ m)':n===6?'une conversion d’unité au carré ou au cube ? (mL ↔ m³, cm² ↔ m², mg ↔ kg)':n===2?'cm ↔ m, ou un pourcentage (× 100) en trop ou en moins ?':n===1?'une virgule mal placée ou une puissance de 10 décalée ?':'vérifie les puissances de 10 et les préfixes (n, µ, m, k, M…).';
    return `Ta réponse est <b>${f} fois ${big(v/A>0?Math.abs(v/A):Math.abs(v/A))}</b> : ${why}`+(s<0?' Et attention au signe.':'')}
  if(near(v,A*3.6)||near(v,A/3.6))return 'Ta réponse est <b>3,6 fois '+big(Math.abs(v/A))+'</b> : conversion km/h ↔ m/s (on divise par 3,6 pour passer en m/s).';
  for(const [f,t] of[[60,'60 (secondes ↔ minutes)'],[3600,'3 600 (secondes ↔ heures)']])if(near(v,A*f)||near(v,A/f))return `Ta réponse est <b>${t.split(' ')[0]} fois ${big(Math.abs(v/A))}</b> : conversion de durée ${t.slice(t.indexOf('('))}.`;
  if(near(v,A*180/Math.PI)||near(v,A*Math.PI/180))return 'Problème d’<b>angle</b> : ta calculatrice est-elle en mode <b>degrés</b> ? (radians ↔ degrés)';
  if(Math.abs(A)!==1&&Math.abs(Math.abs(A)-1)>.15&&near(v,1/A))return 'On dirait que tu as <b>inversé la fraction</b> : tu as calculé b ÷ a au lieu de a ÷ b. Repars de la formule.';
  if(Math.abs(Math.abs(A)-1)>.15&&near(v,A*A))return 'Tu as peut-être oublié une <b>racine carrée</b> (par exemple v = √(2gh)).';
  if(A>0&&Math.abs(A-1)>.15&&near(v,Math.sqrt(A)))return 'Tu as peut-être oublié un <b>carré</b> (v², d², I²…) ou pris une racine en trop.';
  if(near(v,2*A)||near(v,A/2))return 'Ta réponse est <b>2 fois '+big(Math.abs(v/A))+'</b> : as-tu oublié le ½ (E<sub>c</sub> = ½ m v²), un aller-retour, ou un coefficient 2 de l’équation ?';
  if(near(v,A*4.18)||near(v,A/4.18))return 'Facteur 4,18 : vérifie la capacité thermique (c en J·kg⁻¹·°C⁻¹ ou en J·g⁻¹·°C⁻¹).';
  const e=Math.abs(v-A)/Math.abs(A);if(e<.08)return 'Tu y es <b>presque</b> : garde plus de chiffres dans les calculs intermédiaires et n’arrondis qu’à la fin.';
  return null};
