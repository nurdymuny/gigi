(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const state = {i:76, timer:null, mode:'follow', yaw:1.13, elevation:.67, distance:38};
  const colors = {truth:0x277c6b, gps:0xca8a29, report:0x347ebc, fault:0xb34e35, box:0x248675};
  const meter = n => n == null ? 'Unavailable' : `${n.toFixed(3)} m`;
  const text = (id, value) => {$(id).textContent=value;};
  const choice = $('flight-case');
  for (const [kind,label] of [['range','Study II · Independent geometry'],['pilot','Study I · Original confidence'],['degraded','Study III · Time and frame']]) {
    const group=document.createElement('optgroup');group.label=label;
    for(const s of ARCHIVE[kind].sets){const o=document.createElement('option');o.value=`${kind}:${s.id}`;o.textContent=`${s.label} · ${s.armLabel}`;group.append(o);}choice.append(group);
  }
  choice.value='range:gps_bias-honest';
  const selected=()=>{
    const [kind,id]=choice.value.split(':'),set=ARCHIVE[kind].sets.find(s=>s.id===id);
    const track=kind==='pilot'?ARCHIVE.flight.pilot[id]:ARCHIVE.flight.range[set.case];
    const honest=ARCHIVE.range.sets.find(s=>s.id===`${set.case}-honest`);
    return {kind,set,track,row:set.rows[state.i],raw:track.rows[state.i],honest:honest?.rows[state.i]};
  };
  const badge=(label,style)=>`<span class="state ${style}">${label}</span>`;
  const call=(v,e)=>v?badge(e>2?'Confident (wrong)':'Confident',e>2?'no':'yes'):badge('Withheld','wait');
  const verdict=(v,e)=>v==='certified_within'?badge(e>2?'Within (wrong)':'Within',e>2?'no':'yes'):v==='certified_outside'?badge('Outside','no'):badge({refused:'Refused',inconclusive:'Inconclusive'}[v]||'Not tested','wait');
  const dec=(label,value)=>`<div class="classrow"><span>${label}</span>${value}</div>`;
  function instrument(f){
    const {kind,set,row,raw,honest,track}=f;
    const d=kind==='degraded'?honest.d:row.d,w=kind==='degraded'?honest.w:row.w;
    const e=row.e,v=kind==='range'?row.verdict:kind==='degraded'?row.fv:null;
    text('flight-clock',`${row.t.toFixed(1)} s`);text('flight-error',meter(e));$('flight-error').classList.toggle('healthy-error',e<=2);
    const gpsError=raw[2]?Math.hypot(raw[0][0]-raw[2][0],raw[0][1]-raw[2][1]):null;
    text('flight-disagreement',meter(d));text('flight-gps-error',meter(gpsError));text('flight-w2',meter(w));text('flight-alt',meter(raw[0][2]));
    $('flight-time').value=state.i;$('flight-fault-tick').hidden=track.fault==null;$('flight-fault-line').hidden=track.fault==null;
    if(track.fault!=null){text('flight-fault-tick',`Fault command ≈ ${track.fault.toFixed(1)} s`);$('flight-fault-line').style.left=`${Math.max(0,Math.min(100,(track.fault-2)/22.8*100))}%`;}
    let statuses='';if(kind==='pilot')statuses+=dec('ICARUS alone',call(row.ic,e));
    statuses+=dec('ICARUS + GIGI',call(row.prior,e));
    if(kind!=='pilot')statuses+=dec(kind==='range'?'Range witness':'Fused witness',verdict(v,e))+dec('Prior + witness',call(row.both,e));
    else statuses+=dec('Independent geometry',badge('Not in Study I','wait'));
    $('flight-decisions').innerHTML=statuses;
    let note='The aircraft, GPS measurement and estimated position are shown at their recorded coordinates. The reference decision is conditional on its stated bounds.';
    if(!raw[2])note='There is no valid fresh GPS measurement at this scoring epoch. The replay does not invent one. The original advisory withholds rather than calling a missing reading good.';
    else if(e>2&&v==='certified_within')note='Both the report and the hidden displaced reference agree. The witness accepts the wrong position because its frame assumption is false.';
    else if(e>2&&row.prior&&v==='certified_outside')note='The original ICARUS + GIGI check is reassured by agreement. The independent geometry excludes the report: every point in the horizontal box is farther away than the allowed distance.';
    else if(e>2&&row.prior)note='The GPS and estimator have settled close together, but the simulator shows they are wrong. The original combined check accepts this hazardous report.';
    else if(e>2&&!row.prior)note='The report is more than 2 m from simulator truth. The combined prior check withholds confidence at this epoch; withholding is not a corrected position.';
    else if(v==='refused')note='A necessary reference input or frame declaration is unavailable. The geometry refuses instead of supplying a position verdict.';
    else if(kind==='degraded'&&row.anchorok===false)note='The stated anchor allowance is false. A correct binary label does not establish that the real position lies in the box.';
    else if(kind==='degraded'&&row.sv==='inconclusive'&&v==='certified_within')note='The speed-only box is too wide to accept. Paired displacement narrows the present-time horizontal enclosure enough to accept under the model.';
    else if(e<=2&&gpsError>2&&!row.prior)note='GPS has moved away from the actual aircraft while the estimate is still close. The combined check withholds during the disagreement, before both readings can settle at the wrong position.';
    else if(e<=2&&row.prior)note='The estimate is within the 2 m scoring threshold and the original combined check accepts at this epoch.';
    else if(e<=2)note='The actual horizontal error is below the study cutoff, but the original combined rule withholds. That costs healthy coverage.';
    text('flight-story',note);const link=$('flight-proof-link');link.href=kind==='pilot'?'#agreement':kind==='range'?'#geometry':'#time';link.textContent=kind==='pilot'?'Inspect the original checks →':'Inspect the witness calculation →';
    for(const b of document.querySelectorAll('[data-flight-preset]'))b.setAttribute('aria-pressed',String(b.dataset.flightPreset===choice.value));
  }

  let renderer,scene,camera,drone,markers={},posts={},lines={},witness,circle,anchors,flag,visible=true,resizeObserver;
  const host=$('flight-canvas');
  const T=typeof THREE!=='undefined'?THREE:null;
  const vec=p=>new T.Vector3(p[1],p[2],-p[0]);
  const ground=p=>new T.Vector3(p[1],.07,-p[0]);
  const mat=(color,extra={})=>new T.MeshStandardMaterial({color,roughness:.65,metalness:.12,...extra});
  const lineMat=(color,extra={})=>new T.LineBasicMaterial({color,...extra});
  function mesh(geometry,material,parent,x=0,y=0,z=0){const m=new T.Mesh(geometry,material);m.position.set(x,y,z);parent.add(m);return m;}
  function line(points,material,parent=scene,segments=false){const g=new T.BufferGeometry().setFromPoints(points);const l=segments?new T.LineSegments(g,material):new T.Line(g,material);parent.add(l);return l;}
  function put(l,points){l.geometry.dispose();l.geometry=new T.BufferGeometry().setFromPoints(points);}
  function makeDrone(){
    const root=new T.Group(),charcoal=mat(0x263a42),armMat=mat(0x415a62),metal=mat(0x9aafb4,{metalness:.5}),green=mat(0x277c6b),prop=mat(0x667c87,{transparent:true,opacity:.6}),disk=new T.MeshBasicMaterial({color:0x527783,side:T.DoubleSide,transparent:true,opacity:.1,depthWrite:false});
    mesh(new T.BoxGeometry(.92,.25,1.22),charcoal,root,0,.05,0);
    mesh(new T.BoxGeometry(.73,.13,.98),green,root,0,.24,0);
    mesh(new T.BoxGeometry(.48,.08,.55),metal,root,0,.345,-.1);
    mesh(new T.BoxGeometry(.52,.19,.7),charcoal,root,0,-.19,.12);
    mesh(new T.BoxGeometry(.2,.08,.22),mat(0xbce4cd,{emissive:0x226a4d,emissiveIntensity:.35}),root,0,.36,-.48);
    for(const x of [-1.06,1.06])for(const z of [-1.06,1.06]){
      const arm=mesh(new T.BoxGeometry(.15,.15,Math.hypot(x,z)),armMat,root,x/2,.02,z/2);arm.rotation.y=Math.atan2(x,z);
      mesh(new T.CylinderGeometry(.23,.21,.23,20),charcoal,root,x,.13,z);
      mesh(new T.CylinderGeometry(.155,.155,.16,16),metal,root,x,.27,z);
      const blade=mesh(new T.BoxGeometry(1.08,.035,.11),prop,root,x,.39,z);blade.rotation.y=x*z>0?.65:-.65;
      const ring=mesh(new T.CircleGeometry(.56,32),disk,root,x,.37,z);ring.rotation.x=-Math.PI/2;
      mesh(new T.SphereGeometry(.078,12,8),green,root,x,.425,z);
    }
    return root;
  }
  function textSprite(value,color='#46636c',scale=4){
    const c=document.createElement('canvas');c.width=256;c.height=64;const ctx=c.getContext('2d');ctx.clearRect(0,0,c.width,c.height);ctx.fillStyle=color;ctx.font='bold 30px Arial';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(value,128,32);const texture=new T.CanvasTexture(c);texture.colorSpace=T.SRGBColorSpace;const s=new T.Sprite(new T.SpriteMaterial({map:texture,transparent:true,depthWrite:false}));s.scale.set(scale,scale/4,1);scene.add(s);return s;
  }
  function groundScene(){
    const floor=mesh(new T.PlaneGeometry(100,180),mat(0xe0e9e8,{roughness:1,metalness:0}),scene,0,-.03,-50);floor.rotation.x=-Math.PI/2;
    const grid=[];for(let n=-40;n<=140;n+=10)grid.push(new T.Vector3(-50,.01,-n),new T.Vector3(50,.01,-n));for(let e=-50;e<=50;e+=10)grid.push(new T.Vector3(e,.01,40),new T.Vector3(e,.01,-140));line(grid,lineMat(0xb3c8c8),scene,true);
    line([new T.Vector3(0,.018,40),new T.Vector3(0,.018,-140)],lineMat(0x7c9ba2));line([new T.Vector3(-50,.02,0),new T.Vector3(50,.02,0)],lineMat(0x7c9ba2));
    for(let n=0;n<=120;n+=20){const l=textSprite(`${n} N`,'#46636c',4.3);l.position.set(-3,.65,-n);}
    for(const e of [-30,30]){const l=textSprite(`${e} E`,'#46636c',4.5);l.position.set(e,.65,2);}
    const north=textSprite('NORTH','#31576a',9);north.position.set(0,.8,-130);
    anchors=new T.Group();scene.add(anchors);
    for(const [n,e] of [[-20,-30],[120,-30],[-20,30],[120,30]]){
      const p=mesh(new T.CylinderGeometry(.27,.37,.8,12),mat(0x658b88),anchors,e,.4,-n);p.name='Virtual horizontal anchor';
      mesh(new T.SphereGeometry(.23,12,8),mat(0x277c6b),anchors,e,.9,-n);
    }
    flag=new T.Group();scene.add(flag);mesh(new T.CylinderGeometry(.1,.1,2,12),mat(colors.fault),flag,0,1,0);mesh(new T.SphereGeometry(.24,12,12),mat(colors.fault),flag,0,2,0);
  }
  function init(){
    if(!T)throw new Error('Three.js unavailable');
    renderer=new T.WebGLRenderer({antialias:true,alpha:false,preserveDrawingBuffer:true});renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.5));renderer.setClearColor(0xeaf0f1,1);renderer.outputColorSpace=T.SRGBColorSpace;host.prepend(renderer.domElement);
    scene=new T.Scene();scene.background=new T.Color(0xeaf0f1);scene.fog=new T.Fog(0xeaf0f1,160,300);
    camera=new T.PerspectiveCamera(43,1,.1,400);
    scene.add(new T.HemisphereLight(0xffffff,0x829ca4,2.1));const sun=new T.DirectionalLight(0xfffbef,2.4);sun.position.set(30,48,15);scene.add(sun);
    groundScene();drone=makeDrone();drone.scale.setScalar(1.35);scene.add(drone);
    markers.gps=mesh(new T.SphereGeometry(.55,24,16),mat(colors.gps,{emissive:0x7e4a0c,emissiveIntensity:.15}),scene);
    markers.report=mesh(new T.OctahedronGeometry(.7),mat(colors.report,{emissive:0x1d3c65,emissiveIntensity:.12}),scene);
    for(const [key,c] of Object.entries({truth:colors.truth,gps:colors.gps,report:colors.report})){
      posts[key]=line([],lineMat(c,{transparent:true,opacity:.58}));
      lines[key]=line([],lineMat(c,{transparent:true,opacity:.9}),scene,true);
      lines[key+'full']=line([],lineMat(c,{transparent:true,opacity:.2}),scene,true);
      const p=mesh(new T.CircleGeometry(.22,20),new T.MeshBasicMaterial({color:c,side:T.DoubleSide}),scene);p.rotation.x=-Math.PI/2;markers[key+'ground']=p;
    }
    lines.error=line([],lineMat(colors.fault),scene);
    witness=new T.Group();scene.add(witness);witness.userData.fill=mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({color:colors.box,transparent:true,opacity:.20,side:T.DoubleSide,depthWrite:false}),witness);witness.userData.fill.rotation.x=-Math.PI/2;
    witness.userData.edge=line([],lineMat(colors.box),witness);
    circle=line([],lineMat(0xa96f31));
    resizeObserver=new ResizeObserver(()=>draw(selected()));resizeObserver.observe(host);
    if('IntersectionObserver' in window){const io=new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;if(visible)draw(selected());});io.observe(host);}
  }
  const seriesIndex={truth:0,report:1,gps:2};
  function segments(rows,k,end){const out=[];for(let i=1;i<end;i++){const a=rows[i-1][k],b=rows[i][k];if(a&&b)out.push(vec(a),vec(b));}return out;}
  let lastTrack;
  function updateScene(f){
    const [a,b,g,q]=f.raw;drone.position.copy(vec(a));
    // FRD body and NED world both map to Three's x-right, y-up, z-aft axes.
    const basis=new T.Matrix4().makeBasis(new T.Vector3(0,0,-1),new T.Vector3(1,0,0),new T.Vector3(0,-1,0));
    const change=new T.Quaternion().setFromRotationMatrix(basis),logged=new T.Quaternion(q[1],q[2],q[3],q[0]).normalize();drone.quaternion.copy(change).multiply(logged).multiply(change.clone().invert());
    for(const [key,p] of [['truth',a],['report',b],['gps',g]]){
      if(key!=='truth'){markers[key].visible=!!p;if(p)markers[key].position.copy(vec(p));}
      markers[key+'ground'].visible=!!p;posts[key].visible=!!p;
      if(p){markers[key+'ground'].position.copy(ground(p));put(posts[key],[ground(p),vec(p)]);}
      put(lines[key],segments(f.track.rows,seriesIndex[key],state.i+1));
      if(lastTrack!==f.track)put(lines[key+'full'],segments(f.track.rows,seriesIndex[key],f.track.rows.length));
    }
    lastTrack=f.track;put(lines.error,[ground(a),ground(b)]);
    const box=f.kind==='range'?f.row.box:f.kind==='degraded'?f.row.fbox:null;
    anchors.visible=f.kind!=='pilot';witness.visible=!!box;circle.visible=f.kind!=='pilot';
    if(box){const [n0,n1,e0,e1]=box.map(n=>n/100);witness.position.set((e0+e1)/2,.1,-(n0+n1)/2);witness.userData.fill.scale.set(Math.max(.001,e1-e0),Math.max(.001,n1-n0),1);const x=(e1-e0)/2,z=(n1-n0)/2;put(witness.userData.edge,[new T.Vector3(-x,.01,-z),new T.Vector3(x,.01,-z),new T.Vector3(x,.01,z),new T.Vector3(-x,.01,z),new T.Vector3(-x,.01,-z)]);}
    if(circle.visible){const pts=[];for(let i=0;i<=64;i++){const t=i*Math.PI/32;pts.push(new T.Vector3(b[1]+2*Math.cos(t),.09,-b[0]+2*Math.sin(t)));}put(circle,pts);}
    flag.visible=f.track.fault!=null;if(flag.visible){const i=Math.max(0,Math.min(114,Math.round((f.track.fault-2)*5)));flag.position.copy(ground(f.track.rows[i][0]));}
    host.dataset.frame=String(state.i);host.dataset.truth=[...drone.position].map(x=>x.toFixed(6)).join(',');host.dataset.gps=g?[...markers.gps.position].map(x=>x.toFixed(6)).join(','):'unavailable';host.dataset.report=[...markers.report.position].map(x=>x.toFixed(6)).join(',');
  }
  function updateCamera(f){
    const [a,b,g]=f.raw;let target;
    if(state.mode==='follow'){const positions=[a,b,g].filter(Boolean);target=new T.Vector3((Math.min(...positions.map(p=>p[1]))+Math.max(...positions.map(p=>p[1])))/2,7.6,-(Math.min(...positions.map(p=>p[0]))+Math.max(...positions.map(p=>p[0])))/2);}
    else target=new T.Vector3(0,6,-55);
    const r=state.distance*(state.mode==='follow'?1:Math.max(1,1.3/camera.aspect)),phi=state.elevation,theta=state.yaw;
    camera.position.set(target.x+r*Math.cos(phi)*Math.sin(theta),target.y+r*Math.sin(phi),target.z+r*Math.cos(phi)*Math.cos(theta));camera.lookAt(target);camera.updateMatrixWorld();
  }
  function labels(f){
    const [a,b,g]=f.raw,w=host.clientWidth,h=host.clientHeight;
    text('flight-bound-tag',f.kind==='degraded'?'Fused box':'Range box');text('flight-gap-tag',`${f.row.e.toFixed(2)} m horizontal`);
    const specs=[['flight-truth-tag',vec(a),0,-36,'#277c6b'],['flight-report-tag',vec(b),0,-25,'#347ebc'],['flight-gps-tag',g?vec(g):null,0,23,'#ca8a29'],['flight-bound-tag',witness.visible?witness.position:null,0,19,'#248675'],['flight-gap-tag',f.row.e>2?ground(a).lerp(ground(b),.5):null,0,-18,'#b34e35'],['flight-command-tag',flag.visible?flag.position:null,0,20,'#b34e35']];
    const projected=specs.map(([id,p,dx,dy,c])=>{if(!p)return {id,ok:false};const v=p.clone().project(camera),x=(v.x*.5+.5)*w,y=(-v.y*.5+.5)*h;return {id,x,y,dx,dy,c,ok:v.z<=1&&v.z>=-1&&x>=5&&x<=w-5&&y>=5&&y<=h-5};});
    const occupied=[],lines=[];const clamp=(v,l,u)=>Math.max(l,Math.min(u,v));
    for(const s of projected){const el=$(s.id);el.hidden=!s.ok;if(!s.ok)continue;const hw=el.offsetWidth/2,hh=el.offsetHeight/2;
      const candidates=[[s.dx,s.dy],[0,-42],[0,42],[-hw-15,0],[hw+15,0],[-hw-12,-26],[hw+12,-26],[-hw-12,27],[hw+12,27],[0,-67],[0,67],[-hw-24,-43],[hw+24,-43]];
      let placed=null;for(const [dx,dy] of candidates){const x=clamp(s.x+dx,hw+4,w-hw-4),y=clamp(s.y+dy,hh+39,h-hh-4),rect=[x-hw-4,y-hh-3,x+hw+4,y+hh+3];
        const overlap=occupied.some(o=>rect[0]<o[2]&&rect[2]>o[0]&&rect[1]<o[3]&&rect[3]>o[1]);
        const onMark=projected.some(o=>o.ok&&o.id!==s.id&&o.x>=rect[0]&&o.x<=rect[2]&&o.y>=rect[1]&&o.y<=rect[3]);
        if(!overlap&&!onMark){placed={x,y,rect};break;}
      }
      if(!placed){el.hidden=true;continue;}occupied.push(placed.rect);el.style.left=`${placed.x}px`;el.style.top=`${placed.y}px`;
      const lx=clamp(s.x,placed.x-hw,placed.x+hw),ly=clamp(s.y,placed.y-hh,placed.y+hh);
      if(Math.hypot(lx-s.x,ly-s.y)>5)lines.push(`<line x1="${s.x}" y1="${s.y}" x2="${lx}" y2="${ly}" stroke="${s.c}" stroke-width="1" stroke-opacity=".8"/>`);
    }
    const overlay=$('flight-label-lines');overlay.setAttribute('viewBox',`0 0 ${w} ${h}`);overlay.innerHTML=lines.join('');
  }
  function draw(f){
    if(!renderer||!visible)return;
    const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;
    if(renderer.domElement.clientWidth!==w||renderer.domElement.clientHeight!==h||camera.aspect!==w/h){renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();}
    updateScene(f);updateCamera(f);renderer.render(scene,camera);labels(f);
  }
  function refresh(){const f=selected();instrument(f);draw(f);}
  function cameraMode(mode){state.mode=mode;state.yaw=mode==='top'?0.001:1.13;state.elevation=mode==='top'?1.565:mode==='overview'?.82:.67;state.distance=mode==='follow'?38:mode==='top'?145:142;for(const b of document.querySelectorAll('[data-camera]'))b.setAttribute('aria-pressed',String(b.dataset.camera===mode));text('flight-camera-label',`${mode.toUpperCase()} / NED → WORLD`);draw(selected());}
  function stop(){if(state.timer){clearInterval(state.timer);state.timer=null;}$('flight-play').setAttribute('aria-pressed','false');$('flight-play').setAttribute('aria-label','Play 3D flight');$('flight-play').innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5l12 7-12 7z"/></svg>';}
  function play(){stop();if(state.i>=114)state.i=0;refresh();$('flight-play').setAttribute('aria-pressed','true');$('flight-play').setAttribute('aria-label','Pause 3D flight');$('flight-play').innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h4v14H7zM14 5h4v14h-4z"/></svg>';state.timer=setInterval(()=>{if(state.i>=114){stop();return;}state.i++;refresh();},200/Number($('flight-speed').value));}
  $('flight-play').addEventListener('click',()=>state.timer?stop():play());$('flight-rewind').addEventListener('click',()=>{state.i=0;play();});$('flight-speed').addEventListener('change',()=>{if(state.timer)play();});
  $('flight-time').addEventListener('input',()=>{stop();state.i=Number($('flight-time').value);refresh();});choice.addEventListener('change',()=>{stop();refresh();});document.querySelectorAll('[data-flight-preset]').forEach(b=>b.addEventListener('click',()=>{stop();choice.value=b.dataset.flightPreset;state.i=76;refresh();}));
  document.querySelectorAll('[data-camera]').forEach(b=>b.addEventListener('click',()=>cameraMode(b.dataset.camera)));$('flight-reset-camera').addEventListener('click',()=>cameraMode(state.mode));
  let pointer=null;host.addEventListener('pointerdown',e=>{if(e.button!==0)return;pointer=[e.clientX,e.clientY];host.setPointerCapture(e.pointerId);});host.addEventListener('pointermove',e=>{if(!pointer)return;state.yaw-=(e.clientX-pointer[0])*.01;state.elevation=Math.max(.09,Math.min(1.565,state.elevation+(e.clientY-pointer[1])*.008));pointer=[e.clientX,e.clientY];draw(selected());});host.addEventListener('pointerup',()=>pointer=null);host.addEventListener('pointercancel',()=>pointer=null);host.addEventListener('wheel',e=>{if(!renderer)return;e.preventDefault();state.distance=Math.max(9,Math.min(240,state.distance*Math.exp(e.deltaY*.001)));draw(selected());},{passive:false});
  host.addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','+','-','='].includes(e.key))return;e.preventDefault();if(e.key==='ArrowLeft')state.yaw+=.12;if(e.key==='ArrowRight')state.yaw-=.12;if(e.key==='ArrowUp')state.elevation=Math.min(1.565,state.elevation+.1);if(e.key==='ArrowDown')state.elevation=Math.max(.09,state.elevation-.1);if(e.key==='+'||e.key==='=')state.distance=Math.max(9,state.distance*.9);if(e.key==='-')state.distance=Math.min(240,state.distance*1.1);draw(selected());});
  window.addEventListener('pagehide',stop);
  try{init();refresh();}catch(error){console.warn('3D replay unavailable:',error);renderer=null;$('flight-fallback').hidden=false;for(const el of host.querySelectorAll('.flight-scene-tag'))el.hidden=true;instrument(selected());}
})();
