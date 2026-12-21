/* générateur de sujets d'ECE à partir d'une description compacte */
window.ECEGEN=function(o){const {t:T,plot}=G,{sig,fr}=ECE,I=window.ECEICON;
 const scene=o.scene||(p=>{const good=o.mat.filter(m=>m[3]);let s=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><line x1="0" y1="384" x2="600" y2="384" style="stroke:var(--line);stroke-width:2"/>`+T(300,50,o.title,{s:17,b:1});
  good.forEach((m,i)=>{const k=Math.max(0,Math.min(1,p*good.length*1.4-i)),x=60+(i%4)*130,y=110+Math.floor(i/4)*130;s+=`<g transform="translate(${x},${y+(1-k)*20}) scale(1.4)" style="opacity:${k}"><svg width="70" height="70" viewBox="0 0 70 70">${I[m[2]]||''}</svg></g>`+(k>.5?T(x+50,y+118,m[1].split(' (')[0].slice(0,22),{s:11,c:'var(--mut)'}):'')});return s});
 const M=o.meas,Gr=M.graph;
 const graph=ctx=>{const Dd=ctx.data[M.key]||[],f=ctx.fit[M.key];const ser=[{pts:Dd,dots:1}];if(f){const x0=Gr.xr[0],x1=Gr.xr[1];ser.push({pts:[[M.fit==='prop'?0:x0,M.fit==='prop'?0:f.a*x0+f.b],[x1,f.a*x1+(f.b||0)]],w:2,dash:1})}
  return plot(80,40,470,300,Gr.xr,Gr.yr,ser,Gr.xl,Gr.yl,{tx:Gr.tx,ty:Gr.ty}).svg};
 const zq=o.z;
 const parts=[
  {comp:'APP',kind:'choice',title:o.app.title||'S’approprier le problème',html:o.app.html||'',docs:o.app.docs,q:o.app.q,opts:o.app.opts,a:o.app.a,why:o.app.why,hints:o.app.hints,aide:o.app.aide,frame:p=>scene(1)},
  {comp:'ANA',kind:'mat',title:'Choisir le matériel',html:o.matHtml||'<p>Pose sur ta paillasse le matériel nécessaire, et seulement celui-là.</p>',aide:o.matAide},
  {comp:'ANA',kind:'order',title:'Le protocole',q:'Clique sur les étapes dans l’ordre.',steps:o.order,wrong:()=>'Pas encore cette étape : réfléchis à ce qu’il faut faire avant.',aide:o.orderAide||o.order.join(' → '),frame:p=>scene(1)}];
 if(o.ana2)parts.push(Object.assign({comp:'ANA',kind:'choice',frame:p=>scene(1)},o.ana2));
 parts.push({comp:'ANA',kind:'appel',title:'APPEL n°1',ask:'Présente ton matériel et ton protocole.',check:o.check1||['Mon matériel est adapté.','Mon protocole est dans le bon ordre.','Je sais ce que je vais mesurer et tracer.'],resp:o.resp1||'Protocole validé. Tu peux réaliser les mesures.',frame:p=>scene(1)},
  {comp:'REA',kind:'do',title:o.doTitle||'Réaliser le montage',q:o.doQ||'Réalise le montage et lance l’expérience.',dur:5,frame:p=>scene(p)},
  {comp:'REA',kind:'measure',key:M.key,title:M.title,html:M.html,param:M.param,btn:M.btn,cols:M.cols,showY:M.showY||(y=>sig(y,3)),min:M.min||5,testVals:M.testVals,run:M.run,fit:M.fit,need:M.need,needMsg:M.needMsg,fitText:M.fitText,hints:M.hints||['Répartis tes mesures sur toute la plage disponible.'],frame:(p,ctx)=>graph(ctx)},
  {comp:'VAL',kind:'num',title:o.num.title,docs:o.num.docs,html:o.num.html,q:o.num.q,u:o.num.u,a:ctx=>{const f=ctx.fit[M.key];return o.num.a(f||o.num.fb,ctx)},tol:o.num.tol||.04,hints:o.num.hints,aide:o.num.aide,frame:(p,ctx)=>graph(ctx)});
 if(o.num2)parts.push({comp:'VAL',kind:'num',title:o.num2.title,docs:o.num2.docs,html:o.num2.html,q:o.num2.q,u:o.num2.u,a:ctx=>{const f=ctx.fit[M.key];return o.num2.a(f||o.num.fb,ctx)},tol:o.num2.tol||.04,hints:o.num2.hints,aide:o.num2.aide,frame:(p,ctx)=>graph(ctx)});
 parts.push({comp:'VAL',kind:'choice',title:zq.title||'Comparer à la valeur de référence',docs:zq.docs,html:zq.html,q:'Que conclure ?',opts:[zq.ok,zq.ko,zq.other||'On ne peut rien conclure sans refaire toutes les mesures.'],a:zq.a||0,why:zq.why||[,zq.whyKo||'Calcule z avec ta valeur : il est inférieur à 2.','La comparaison est possible avec l’incertitude donnée.'],hints:[zq.hint||'z = |valeur mesurée − valeur de référence| ÷ u.'],aide:zq.aide||'z < 2 : résultat compatible avec la référence.',frame:(p,ctx)=>graph(ctx)},
  {comp:'VAL',kind:'appel',title:'APPEL n°2',ask:'Présente ta courbe, ta valeur et ta comparaison.',check:['Mes points sont bien répartis.','J’ai exploité le modèle.','J’ai calculé z.'],resp:o.resp2||'Bonne exploitation : passe à la conclusion.',frame:(p,ctx)=>graph(ctx)},
  {comp:'COM',kind:'text',title:'Conclure',q:'Réponds au problème posé.',model:o.model,crit:o.crit,frame:(p,ctx)=>graph(ctx)},
  {kind:'end',title:'Bilan',html:'<p>Le sujet est terminé.</p>',frame:(p,ctx)=>graph(ctx)});
 return{rand:o.rand,setup:o.setup,id:o.id,n:o.n,lv:o.lv||'tspe',theme:o.theme,title:o.title,dur:60,contexte:o.ctx,docs:o.docs,
  materiel:o.mat.map(m=>m[3]?{id:m[0],name:m[1],icon:m[2],good:1,hint:m[4]}:{id:m[0],name:m[1],icon:m[2],why:m[4]}),parts,bareme:o.bareme||{APP:3,ANA:6,REA:4,VAL:5,COM:2}}};
