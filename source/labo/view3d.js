{
const L=window.LAB,host=document.getElementById('view');
host.style.aspectRatio='4/3';host.style.minHeight='360px';
const ovb=id=>document.getElementById(id);
if(!window.THREE||!THREE.OrbitControls){host.innerHTML='<p class="small" style="padding:16px">La vue 3D n’a pas pu se charger (connexion ou navigateur). Le reste du labo fonctionne.</p>';const o=ovb('ov');if(o)o.style.display='none'}
else{
const T=THREE;
const rd=new T.WebGLRenderer({antialias:true});rd.setPixelRatio(Math.min(2,devicePixelRatio||1));
rd.shadowMap.enabled=true;rd.shadowMap.type=T.PCFSoftShadowMap;rd.outputEncoding=T.sRGBEncoding;
host.appendChild(rd.domElement);
const sc=new T.Scene();sc.background=new T.Color(0xe6e6e6);sc.fog=new T.Fog(0xe6e6e6,20,36);
const cam=new T.PerspectiveCamera(38,4/3,.1,100);
const oc=new T.OrbitControls(cam,rd.domElement);oc.enableDamping=true;oc.maxPolarAngle=1.42;oc.minDistance=2.2;oc.maxDistance=16;
sc.add(new T.HemisphereLight(0xffffff,0x8a8a8a,.8));
const dl=new T.DirectionalLight(0xffffff,.75);dl.position.set(-3,9,6);dl.castShadow=true;dl.shadow.mapSize.set(2048,2048);
Object.assign(dl.shadow.camera,{left:-9,right:9,top:7,bottom:-7,near:1,far:25});dl.shadow.bias=-.0006;sc.add(dl);
const M=(c,r=.75,m=0)=>new T.MeshStandardMaterial({color:c,roughness:r,metalness:m});
const add=(g,m,x,y,z,par)=>{const me=new T.Mesh(g,m);me.position.set(x,y,z);me.castShadow=true;me.receiveShadow=true;(par||sc).add(me);return me};
const FONT='Arial,"Helvetica Neue",Helvetica,sans-serif';
const texs=[];
function tex(w,h,draw){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;t.anisotropy=4;const re=()=>{g.clearRect(0,0,w,h);draw(g,w,h);t.needsUpdate=true};re();texs.push(re);return{t,re,g}}
function label(txt,x,y,z,s=.4){const{t}=tex(128,128,(g)=>{g.font='700 80px '+FONT;g.textAlign='center';g.textBaseline='middle';g.lineWidth=12;g.strokeStyle='#fff';g.strokeText(txt,64,68);g.fillStyle='#111';g.fillText(txt,64,68)});const sp=new T.Sprite(new T.SpriteMaterial({map:t}));sp.position.set(x,y,z);sp.scale.set(s,s,s);sc.add(sp);return sp}

/* paillasse */
add(new T.BoxGeometry(15,.4,8),M(0xcfcfcf,.95),0,-.2,0).castShadow=false;
add(new T.BoxGeometry(6.4,.06,4),M(0xf6f6f6,.85),.15,.03,0).castShadow=false;

/* fils */
const Y=.1,wm=M(0xb4b4b4,.35,.55);
function wire(pts){const cp=new T.CurvePath();for(let i=1;i<pts.length;i++)cp.add(new T.LineCurve3(new T.Vector3(pts[i-1][0],Y,pts[i-1][1]),new T.Vector3(pts[i][0],Y,pts[i][1])));
  add(new T.TubeGeometry(cp,pts.length*30,.035,8,false),wm,0,0,0);for(const p of pts)add(new T.SphereGeometry(.035,10,8),wm,p[0],Y,p[1])}
wire([[-2.4,1.4],[-2.4,-1.4],[-1.6,-1.4]]);
wire([[-1.0,-1.4],[2.18,-1.4],[2.18,0]]);
wire([[2.62,0],[2.62,1.4],[-2.4,1.4]]);
wire([[-1.4,-.9],[-1.4,1.4]]);

/* générateur */
add(new T.BoxGeometry(.6,.6,1.15),M(0x3a3a3a,.6),-2.4,.3,0);
add(new T.CylinderGeometry(.12,.12,.12,20),M(0xdddddd,.3,.6),-2.4,.3,-.62).rotation.x=Math.PI/2;
add(new T.CylinderGeometry(.09,.09,.1,20),M(0x666666,.4,.5),-2.4,.3,.62).rotation.x=Math.PI/2;
label('E',-2.4,.95,0);label('+',-2.4,.8,-.8,.3);label('−',-2.4,.8,.8,.3);

/* interrupteur */
const kb=add(new T.BoxGeometry(1,.05,1),M(0x8a8a8a,.8),-1.3,.07,-1.15);
const cm=M(0x999999,.3,.7);
for(const p of [[-1.6,-1.4],[-1.4,-.9],[-1.0,-1.4]])add(new T.CylinderGeometry(.07,.07,.16,16),cm,p[0],.12,p[1]);
const lg=new T.Group();lg.position.set(-1.0,.2,-1.4);sc.add(lg);
const tg=new T.Group();lg.add(tg);
add(new T.BoxGeometry(.66,.04,.07),M(0x777777,.3,.7),.33,0,0,tg);
add(new T.CylinderGeometry(.06,.06,.28,16),M(0x1e1e1e,.6),.5,.13,0,tg);
const kh=new T.Mesh(new T.BoxGeometry(1.3,.9,1.4),new T.MeshBasicMaterial({transparent:true,opacity:0,depthWrite:false}));kh.position.set(-1.3,.4,-1.15);sc.add(kh);
label('1',-1.65,.5,-1.7,.28);label('2',-1.65,.5,-.75,.28);label('K',-.9,.75,-1.85,.36);
const LEV={ouvert:{y:Math.PI,z:.75},charge:{y:Math.PI,z:0},decharge:{y:Math.atan2(-.5,-.4),z:0}};
let ly=Math.PI,lz=.75;

/* résistance */
const rz=-1.4;
add(new T.CylinderGeometry(.13,.13,.9,24),M(0xd2d2d2,.55),.3,.13,rz).rotation.z=Math.PI/2;
[[-.27,0x222222],[-.15,0x222222],[-.03,0x555555],[.27,0x999999]].forEach(([o,c])=>add(new T.CylinderGeometry(.137,.137,.06,24),M(c,.5),.3+o,.13,rz).rotation.z=Math.PI/2);
label('R',.3,.6,rz);

/* condensateur plan (armatures perpendiculaires à x) */
const pm=M(0xa8a8a8,.3,.65),PX1=2.18,PX2=2.62,PY=.62;
add(new T.BoxGeometry(.04,1,1),pm,PX1,PY,0);add(new T.BoxGeometry(.04,1,1),pm,PX2,PY,0);
label('C',2.4,1.45,0);
const sgn=s=>tex(64,64,g=>{g.fillStyle='#fff';g.beginPath();g.arc(32,32,28,0,7);g.fill();g.lineWidth=4;g.strokeStyle='#111';g.stroke();g.fillStyle='#111';g.fillRect(16,29,32,6);if(s)g.fillRect(29,16,6,32)}).t;
const tP=sgn(1),tM=sgn(0),qp=[],qm=[],G4=[-.33,-.11,.11,.33];
for(const a of G4)for(const b of G4){const p=new T.Sprite(new T.SpriteMaterial({map:tP}));p.position.set(PX1+.07,PY+a,b);p.scale.set(.13,.13,.13);sc.add(p);qp.push(p);
  const m=new T.Sprite(new T.SpriteMaterial({map:tM}));m.position.set(PX2-.07,PY+a,b);m.scale.set(.13,.13,.13);sc.add(m);qm.push(m)}
const fm=new T.MeshBasicMaterial({color:0x222222,transparent:true,opacity:0});
for(const a of [-.25,0,.25])for(const b of [-.25,0,.25]){const f=new T.Mesh(new T.CylinderGeometry(.008,.008,.36,6),fm);f.rotation.z=Math.PI/2;f.position.set(2.4,PY+a,b);sc.add(f)}

/* électrons */
const PC=L.mkPath([[-2.4,1.4],[-2.4,-1.4],[-1.6,-1.4],[-1.0,-1.4],[2.18,-1.4],[2.18,0],[2.62,0],[2.62,1.4],[-2.4,1.4]]),GC=5;
const PD=L.mkPath([[-1.4,1.4],[-1.4,-.9],[-1.0,-1.4],[2.18,-1.4],[2.18,0],[2.62,0],[2.62,1.4],[-1.4,1.4]]),GD=4;
const NE=44,em=new T.MeshStandardMaterial({color:0x111111,roughness:.4}),eg=new T.SphereGeometry(.05,12,10),els=[];
for(let k=0;k<NE;k++){const e=new T.Mesh(eg,em);sc.add(e);els.push(e)}

/* oscilloscope */
const og=new T.Group();og.position.set(.2,0,-3.05);sc.add(og);
add(new T.BoxGeometry(2.5,1.6,1),M(0x4a4a4a,.6),0,.8,0,og);
add(new T.BoxGeometry(1.66,1.36,.02),M(0x222222,.5),-.3,.85,.505,og);
const scopeTex=new T.CanvasTexture(document.getElementById('scope'));scopeTex.encoding=T.sRGBEncoding;
const scr=new T.Mesh(new T.PlaneGeometry(1.55,1.24),new T.MeshBasicMaterial({map:scopeTex,toneMapped:false}));scr.position.set(-.3,.85,.52);og.add(scr);
for(const [x,y] of [[.75,1.25],[1.0,1.25],[.75,.9],[1.0,.9],[.75,.55],[1.0,.55]])add(new T.CylinderGeometry(.08,.08,.08,20),M(0x1a1a1a,.5),x,y,.53,og).rotation.x=Math.PI/2;
const cable=(pts,c)=>add(new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(p=>new T.Vector3(...p))),60,.022,8,false),M(c,.6),0,0,0);
cable([[1.05,.3,-2.54],[1.5,.12,-2.1],[1.9,.12,-1.2],[2.1,.5,-.7],[2.18,1.16,-.35]],0x2a2a2a);

/* multimètre */
const mg=new T.Group();mg.position.set(4.0,0,.5);mg.rotation.y=-.55;sc.add(mg);
add(new T.BoxGeometry(.95,1.4,.22),M(0x303030,.65),0,.7,0,mg);
let mtxt=['0,00 V','0,000 mA'];
const mt=tex(320,190,(g,w,h)=>{g.fillStyle='#eeeeee';g.fillRect(0,0,w,h);g.fillStyle='#111';g.font='700 64px '+FONT;g.textAlign='right';g.fillText(mtxt[0],w-18,82);g.font='400 40px '+FONT;g.fillText(mtxt[1],w-18,160);g.textAlign='left';g.font='700 30px '+FONT;g.fillText('V',16,44);g.fillText('A',16,128)});
const ms=new T.Mesh(new T.PlaneGeometry(.78,.46),new T.MeshBasicMaterial({map:mt.t,toneMapped:false}));ms.position.set(0,1.08,.115);mg.add(ms);
add(new T.CylinderGeometry(.2,.2,.06,28),M(0x151515,.5),0,.55,.12,mg).rotation.x=Math.PI/2;
cable([[3.62,.25,.78],[3.2,.12,.9],[2.75,.3,.5],[2.62,1.16,.35]],0x222222);
cable([[3.78,.25,.7],[3.4,.12,1.2],[2.3,.25,1.0],[2.18,1.16,.35]],0x777777);

/* manuel */
const bk=new T.Group();bk.position.set(-5.2,0,.6);sc.add(bk);
const paper=M(0xf4f4f4,.95);
add(new T.BoxGeometry(2.1,.05,2.8),M(0x2b2b2b,.7),0,.025,0,bk);
const page=tex(1024,1366,(g,w,h)=>{g.fillStyle='#fbfbfb';g.fillRect(0,0,w,h);g.fillStyle='#111';let y=110;const P=(t,s,b,dy)=>{g.font=(b?'700 ':'400 ')+s+'px '+FONT;g.fillText(t,80,y);y+=dy};
  P('Chapitre 14',38,0,70);P('Le condensateur',72,1,110);
  P('Capacité',40,1,56);P('q = C × uC      (C en farads)',42,0,90);
  P('Intensité',40,1,56);P('i = dq/dt = C × duC/dt',42,0,90);
  P('Charge (K en 1)',40,1,56);P('uC(t) = E (1 − e^(−t/τ))',42,0,90);
  P('Décharge (K en 2)',40,1,56);P('uC(t) = U₀ × e^(−t/τ)',42,0,90);
  P('Temps caractéristique',40,1,56);P('τ = R × C   ·   63 % à t = τ   ·   5τ : fini',42,0,40);
  g.strokeStyle='#999';g.lineWidth=3;g.beginPath();g.moveTo(80,1260);g.lineTo(940,1260);g.moveTo(80,1260);g.lineTo(80,1080);g.stroke();
  g.setLineDash([12,10]);g.beginPath();g.moveTo(80,1100);g.lineTo(940,1100);g.stroke();g.setLineDash([]);
  g.strokeStyle='#111';g.lineWidth=6;g.beginPath();for(let i=0;i<=100;i++){const x=80+i*8.6,y=1260-160*(1-Math.exp(-i/20));i?g.lineTo(x,y):g.moveTo(x,y)}g.stroke();
  g.font='400 32px '+FONT;g.fillStyle='#555';g.fillText('Vérifie tout cela au poste de labo.',80,1330)});
const pmats=[paper,paper,new T.MeshStandardMaterial({map:page.t,roughness:.95}),paper,paper,paper];
add(new T.BoxGeometry(2,.24,2.7),pmats,0,.17,0,bk);
const cvt=tex(1024,1366,(g,w,h)=>{g.fillStyle='#efefef';g.fillRect(0,0,w,h);g.strokeStyle='#111';g.lineWidth=10;g.strokeRect(50,50,w-100,h-100);g.fillStyle='#111';
  g.font='400 44px '+FONT;g.fillText('Physique-chimie · Terminale spécialité',110,180);g.font='700 120px '+FONT;g.fillText('Le',110,560);g.fillText('condensateur',110,700);
  g.font='400 56px '+FONT;g.fillText('Chapitre 14',110,800);g.lineWidth=14;g.beginPath();g.moveTo(300,1080);g.lineTo(470,1080);g.moveTo(470,960);g.lineTo(470,1200);g.moveTo(554,960);g.lineTo(554,1200);g.moveTo(554,1080);g.lineTo(724,1080);g.stroke()});
const inner=tex(256,342,(g,w,h)=>{g.fillStyle='#f6f6f6';g.fillRect(0,0,w,h);g.strokeStyle='#ddd';g.lineWidth=2;for(let y=40;y<h;y+=22){g.beginPath();g.moveTo(20,y);g.lineTo(w-20,y);g.stroke()}});
const cd=M(0xd8d8d8,.8);
const cp=new T.Group();cp.position.set(-1.05,.3,0);bk.add(cp);
const cover=add(new T.BoxGeometry(2.1,.05,2.8),[cd,cd,new T.MeshStandardMaterial({map:cvt.t,roughness:.8}),new T.MeshStandardMaterial({map:inner.t,roughness:.9}),cd,cd],1.05,0,0,cp);
let ca=0,caT=0;

/* caméra */
const VIEWS={book:{p:[-5.2,4.4,4.0],t:[-5.2,.2,.5]},lab:{p:[.7,5.9,7.7],t:[.6,.4,-.4]}};
cam.position.set(...VIEWS.book.p);oc.target.set(...VIEWS.book.t);
let tw=null;
function go(k){const a=VIEWS[k];tw={p0:cam.position.clone(),t0:oc.target.clone(),p1:new T.Vector3(...a.p),t1:new T.Vector3(...a.t),k:0}}
const ov=ovb('ov'),bO=ovb('bOpen'),bL=ovb('bLab'),bB=ovb('bBook');
function showOv(m){bO.hidden=m!=='closed';bL.hidden=m!=='open';bB.hidden=m!=='lab'}
showOv('closed');
bO.onclick=()=>{caT=Math.PI*.985;showOv('open')};
bL.onclick=()=>{go('lab');showOv('lab')};
bB.onclick=()=>{go('book');showOv('open')};

/* clics dans la scène */
const rc=new T.Raycaster(),pt=new T.Vector2();let down=null;
rd.domElement.addEventListener('pointerdown',e=>{down=[e.clientX,e.clientY]});
rd.domElement.addEventListener('pointerup',e=>{if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>6)return;const r=rd.domElement.getBoundingClientRect();
  pt.set((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1);rc.setFromCamera(pt,cam);
  if(rc.intersectObjects([lg,kh,kb],true).length)L.cycle();else if(rc.intersectObject(cover,false).length&&caT===0){bO.onclick()}});

const ro=new ResizeObserver(()=>{const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;rd.setSize(w,h,false);rd.domElement.style.width='100%';rd.domElement.style.height='100%';cam.aspect=w/h;cam.updateProjectionMatrix()});ro.observe(host);
if(document.fonts)document.fonts.ready.then(()=>texs.forEach(f=>f()));

let ph=0,nq=-1,tick=0;
L.view={frame(dr){
  const S=L.S,dch=S.pos==='decharge',P=dch?PD:PC,G=dch?GD:GC;
  ph-=L.iNow()*L.R()/12*2.2*dr;
  for(let k=0;k<NE;k++){const a=L.at(P,ph+k*P.L/NE),e=els[k];e.position.set(a.p[0],Y,a.p[1]);e.visible=a.seg!==G}
  const x=Math.max(0,Math.min(1,L.uNow()/12)),n=Math.round(x*16);
  if(n!==nq){nq=n;qp.forEach((s,i)=>s.visible=i<n);qm.forEach((s,i)=>s.visible=i<n)}
  fm.opacity=.75*x;
  const lv=LEV[S.pos],f=Math.min(1,dr*10);ly+=(lv.y-ly)*f;lz+=(lv.z-lz)*f;lg.rotation.y=ly;tg.rotation.z=lz;
  ca+=(caT-ca)*Math.min(1,dr*3.5);cp.rotation.z=ca;
  if(tw){tw.k=Math.min(1,tw.k+dr/1.6);const s=tw.k<.5?2*tw.k*tw.k:1-(-2*tw.k+2)**2/2;cam.position.lerpVectors(tw.p0,tw.p1,s);oc.target.lerpVectors(tw.t0,tw.t1,s);if(tw.k>=1)tw=null}
  const nt=[document.getElementById('mU').textContent,document.getElementById('mI').textContent];
  if(++tick%4===0&&(nt[0]!==mtxt[0]||nt[1]!==mtxt[1])){mtxt=nt;mt.re()}
  scopeTex.needsUpdate=true;
  oc.update();rd.render(sc,cam);
}};
}
}
