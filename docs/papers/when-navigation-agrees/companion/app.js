(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const palette={ink:'#20272d',muted:'#66747a',grid:'#e5ebed',blue:'#256caa',teal:'#287c72',red:'#b54b32',gold:'#a26320',gray:'#858f96'};
  const fmt=(n,p=3)=>n===null||n===undefined?'Unavailable':Number(n).toFixed(p);
  const meter=n=>n==null?'Unavailable':`${fmt(n)} m`;
  const ms=n=>n==null?'Unavailable':`${fmt(n/1000,2)} ms`;
  const text=(id,s)=>{$(id).textContent=s;};
  for(const key of ['pilot','range','degraded']){
    const group=ARCHIVE[key];for(const set of group.sets)set.rows=set.rows.map(values=>Object.fromEntries(group.keys.map((k,i)=>[k,values[i]])));
  }
  const state={pilot:{id:'gps_bias-native',i:76,truth:false,timer:null},range:{id:'gps_bias-honest',i:76,anchor:0,timer:null},degraded:{id:'nominal-combined',i:76,timer:null}};
  const dataset=k=>ARCHIVE[k].sets.find(s=>s.id===state[k].id);
  const current=k=>dataset(k).rows[state[k].i];
  const safeMarkup=(value,type)=>`<span class="state ${type}">${value}</span>`;
  const reportState=(call,error,showTruth=true)=>call?safeMarkup(showTruth&&error>2?'Confident (wrong)':'Confident',showTruth&&error>2?'no':'yes'):safeMarkup('Withheld','wait');
  const verdictNames={certified_within:'Within',certified_outside:'Outside',inconclusive:'Inconclusive',refused:'Refused'};
  const verdictHTML=(v,e)=>safeMarkup(v==='certified_within'&&e>2?'Within (wrong)':verdictNames[v]||'Unavailable',v==='certified_within'?(e>2?'no':'yes'):v==='certified_outside'?'no':'wait');
  const reasonNames={bounded_range_rectangle:'Bounded range rectangle',bounded_box:'Bounded current rectangle',independence_not_declared:'Reference independence not declared',missing_anchor:'Required range unavailable',range_clock_unavailable_or_stale:'Range clock unavailable or stale',position_unavailable:'Position unavailable',empty_interval_intersection:'Range intervals inconsistent',frame_untrusted:'Frame is untrusted',nontranslation_frame:'Rotation outside this model',clock_unavailable_or_stale:'Clock bound unavailable or stale',empty_range_intersection:'Range intervals inconsistent',empty_motion_intersection:'Motion bounds inconsistent'};
  const cls=(label,value)=>`<div class="classrow"><span>${label}</span>${value}</div>`;
  function setupSelect(k){
    const select=$(k+'-case'); for(const s of ARCHIVE[k].sets){const o=document.createElement('option');o.value=s.id;o.textContent=`${s.label} · ${s.armLabel}`;select.append(o);}
    select.value=state[k].id;select.addEventListener('change',()=>{stop(k);state[k].id=select.value;render(k);});
    const slider=$(k+'-time');slider.value=state[k].i;slider.addEventListener('input',()=>{stop(k);state[k].i=Number(slider.value);render(k);});
  }
  function setIndex(k,i){state[k].i=Math.max(0,Math.min(dataset(k).rows.length-1,i));render(k);}
  function stop(k){if(state[k].timer){clearInterval(state[k].timer);state[k].timer=null;}const b=document.querySelector(`[data-play="${k}"]`);b.setAttribute('aria-pressed','false');b.setAttribute('aria-label',`Play ${k} timeline`);b.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5l12 7-12 7z"/></svg>';}
  function play(k){if(state[k].timer){stop(k);return;}if(state[k].i===114)setIndex(k,0);const b=document.querySelector(`[data-play="${k}"]`);b.setAttribute('aria-pressed','true');b.setAttribute('aria-label',`Pause ${k} timeline`);b.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h4v14H7zM14 5h4v14h-4z"/></svg>';state[k].timer=setInterval(()=>{if(state[k].i>=114){stop(k);return;}setIndex(k,state[k].i+1);},160);}
  function render(k){$(k+'-time').value=state[k].i;text(k+'-clock',`${fmt(current(k).t,1)} s`);if(k==='pilot')pilot();if(k==='range')range();if(k==='degraded')degraded();}

  function seriesChart(){
    const host=$('pilot-chart'),rows=dataset('pilot').rows,r=current('pilot');const w=Math.max(260,host.clientWidth-16),h=260,L=36,R=12,T=8,B=28;
    const X=t=>L+(t-2)/(24.8-2)*(w-L-R),Y=y=>h-B-y/20*(h-T-B);
    let g=`<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="GPS disagreement and GIGI shift versus elapsed time${state.pilot.truth?', including true error':''}"><title>Navigation disagreement over the archived flight</title>`;
    for(const n of [0,5,10,15,20])g+=`<line x1="${L}" y1="${Y(n)}" x2="${w-R}" y2="${Y(n)}" stroke="${palette.grid}"/><text x="${L-7}" y="${Y(n)+3}" text-anchor="end" fill="${palette.muted}" font-size="10">${n}</text>`;
    for(const n of [5,10,15,20])g+=`<line x1="${X(n)}" y1="${T}" x2="${X(n)}" y2="${h-B}" stroke="#edf0f0"/><text x="${X(n)}" y="${h-9}" text-anchor="middle" font-size="10" fill="${palette.muted}">${n}</text>`;
    g+=`<line x1="${L}" x2="${w-R}" y1="${Y(2)}" y2="${Y(2)}" stroke="${palette.gold}" stroke-width="1.2" stroke-dasharray="3 3"/><line x1="${X(5)}" x2="${X(5)}" y1="${T}" y2="${h-B}" stroke="#aab6ba" stroke-dasharray="4 4"/><text x="${X(5)+4}" y="${T+10}" font-size="10" fill="${palette.muted}">5 s</text>`;
    for(const [key,c,dash] of [['d',palette.blue,''],['w',palette.teal,'5 3'],...(state.pilot.truth?[['e',palette.red,'']]:[])]){
      let path='',prev=false;for(const s of rows){const y=s[key];if(y==null){prev=false;continue;}path+=`${prev?'L':'M'}${X(s.t).toFixed(2)},${Y(y).toFixed(2)} `;prev=true;}
      g+=`<path d="${path}" fill="none" stroke="${c}" stroke-width="1.8" stroke-dasharray="${dash}" stroke-linejoin="round"/>`;if(r[key]!=null)g+=`<circle cx="${X(r.t)}" cy="${Y(r[key])}" r="3.6" fill="${c}" stroke="white" stroke-width="1"/>`;
    }
    g+=`<line x1="${X(r.t)}" x2="${X(r.t)}" y1="${T}" y2="${h-B}" stroke="${palette.ink}" stroke-opacity=".55"/><line x1="${L}" x2="${w-R}" y1="${h-B}" y2="${h-B}" stroke="${palette.muted}"/><text x="${w-R}" y="${h-9}" text-anchor="end" font-size="10" fill="${palette.muted}">seconds</text></svg>`;
    host.innerHTML=g;host.firstChild.addEventListener('click',e=>{const b=e.currentTarget.getBoundingClientRect(),x=(e.clientX-b.left)*w/b.width;stop('pilot');setIndex('pilot',Math.round((x-L)/(w-L-R)*114));});
  }
  function pilot(){
    const r=current('pilot');seriesChart();text('pilot-residual',meter(r.d));text('pilot-w2',meter(r.w));text('pilot-error',state.pilot.truth?meter(r.e):'Hidden');
    $('pilot-decisions').innerHTML=cls('ICARUS',reportState(r.ic,r.e,state.pilot.truth))+cls('ICARUS + GIGI',reportState(r.prior,r.e,state.pilot.truth))+cls('Conventional check',reportState(r.conv,r.e,state.pilot.truth));
    $('pilot-legend').querySelector('.truth-legend').hidden=!state.pilot.truth;$('prediction').hidden=state.pilot.truth;
    $('truth-toggle').textContent=state.pilot.truth?'Hide simulator truth':'Reveal simulator truth';$('truth-toggle').setAttribute('aria-pressed',String(state.pilot.truth));
    let note='The green diagnostic compares the recent distribution of disagreement to the calm flight’s recorded distribution. A small number here is not a probability of correct navigation.';
    if(state.pilot.truth){if(r.e>2&&r.prior)note=`The combined check accepts, even though the true error is ${fmt(r.e,2)} m. Agreement can return after both readings have shifted together.`;else if(r.e>2)note=`The true error exceeds 2 m and the combined check withholds confidence. This is a refusal, not a correction of the reported position.`;else if(!r.prior)note='The report is within 2 m, but the prior check withholds confidence. An abstention can protect against error at a cost in healthy coverage.';else note='At this observation the report is within the study threshold and the prior check accepts.';}
    text('pilot-annotation',note);
  }
  const anchors=[[-20,-30],[120,-30],[-20,30],[120,30]];
  const rectM=b=>b?b.map(v=>v/100):null;
  const point=(p)=>Array.isArray(p)&&p.every(Number.isFinite);
  const coords=r=>({p:point([r.px,r.py])?[r.px,r.py]:null,t:point([r.x,r.y])?[r.x,r.y]:null});
  function niceStep(n){const p=10**Math.floor(Math.log10(n));const q=n/p;return (q<1.5?1:q<3?2:q<7?5:10)*p;}
  function map(hostId,{p,t,boxes=[],overview=false,selected=0,ranges=[],refused=false,show={} }){
    const host=$(hostId),w=Math.max(260,host.clientWidth-16),h=overview?275:307,L=40,R=13,T=13,B=32;
    let pts=[];if(p)pts.push(p,[p[0]-2,p[1]-2],[p[0]+2,p[1]+2]);if(t)pts.push(t);for(const b of boxes)if(b.b)pts.push([b.b[0],b.b[2]],[b.b[1],b.b[3]]);if(overview)pts.push(...anchors);
    if(!pts.length)pts=[[0,0],[1,1]];let x0=Math.min(...pts.map(q=>q[0])),x1=Math.max(...pts.map(q=>q[0])),y0=Math.min(...pts.map(q=>q[1])),y1=Math.max(...pts.map(q=>q[1]));
    const margin=overview?8:Math.max(.7,Math.max(x1-x0,y1-y0)*.08);x0-=margin;x1+=margin;y0-=margin;y1+=margin;
    const scale=Math.min((w-L-R)/Math.max(1,x1-x0),(h-T-B)/Math.max(1,y1-y0));const cx=(x0+x1)/2,cy=(y0+y1)/2;
    const X=x=>L+(w-L-R)/2+(x-cx)*scale,Y=y=>T+(h-T-B)/2-(y-cy)*scale;
    const xmin=cx-(w-L-R)/(2*scale),xmax=cx+(w-L-R)/(2*scale),ymin=cy-(h-T-B)/(2*scale),ymax=cy+(h-T-B)/(2*scale);
    const clip=hostId+'-clip';let g=`<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Equal-scale north-east geometry"><title>Equal-scale north-east geometry at selected observation</title><defs><clipPath id="${clip}"><rect x="${L}" y="${T}" width="${w-L-R}" height="${h-T-B}"/></clipPath></defs>`;
    const dx=niceStep((xmax-xmin)/5),dy=niceStep((ymax-ymin)/4),tick=n=>Math.abs(n)<1e-8?'0':Number(n.toPrecision(4)).toString();
    for(let x=Math.ceil(xmin/dx)*dx;x<=xmax+1e-8;x+=dx)g+=`<line x1="${X(x)}" x2="${X(x)}" y1="${T}" y2="${h-B}" stroke="${palette.grid}"/><text x="${X(x)}" y="${h-13}" font-size="10" text-anchor="middle" fill="${palette.muted}">${tick(x)}</text>`;
    for(let y=Math.ceil(ymin/dy)*dy;y<=ymax+1e-8;y+=dy)g+=`<line x1="${L}" x2="${w-R}" y1="${Y(y)}" y2="${Y(y)}" stroke="${palette.grid}"/><text x="${L-6}" y="${Y(y)+3}" font-size="10" text-anchor="end" fill="${palette.muted}">${tick(y)}</text>`;
    g+=`<g clip-path="url(#${clip})">`;
    if(overview){const a=anchors[selected],r=ranges[selected];if(r!=null){g+=`<circle cx="${X(a[0])}" cy="${Y(a[1])}" r="${r/100*scale}" fill="none" stroke="${palette.blue}" stroke-width="${Math.max(1, .2*scale)}" stroke-opacity=".7" stroke-dasharray="4 3"/>`;}for(let i=0;i<4;i++){const a=anchors[i],right=i%2===1;g+=`<circle cx="${X(a[0])}" cy="${Y(a[1])}" r="${i===selected?5:4}" fill="${i===selected?palette.blue:'#fff'}" stroke="${palette.blue}" stroke-width="1.8"/><text x="${X(a[0])+(right?-7:7)}" y="${Y(a[1])-7}" text-anchor="${right?'end':'start'}" font-size="11" fill="${palette.blue}">A${i+1}</text>`;}}
    if(p&&!overview)g+=`<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="${2*scale}" fill="#a2632006" stroke="${palette.gold}" stroke-width="1.3" stroke-dasharray="3 3"/>`;
    for(const b of boxes){if(!b.b||b.visible===false)continue;const [l,u,d,h0]=b.b;g+=`<rect x="${X(l)}" y="${Y(h0)}" width="${Math.max(.8,(u-l)*scale)}" height="${Math.max(.8,(h0-d)*scale)}" rx="0" fill="${b.color}" fill-opacity="${b.fill||.06}" stroke="${b.color}" stroke-width="1.8" ${b.dash?'stroke-dasharray="5 3"':''}><title>${b.label}</title></rect>`;}
    if(p&&t&&Math.hypot(p[0]-t[0],p[1]-t[1])>.5)g+=`<line x1="${X(p[0])}" x2="${X(t[0])}" y1="${Y(p[1])}" y2="${Y(t[1])}" stroke="${palette.red}" stroke-dasharray="4 4" stroke-opacity=".75"/>`;
    if(t)g+=`<circle cx="${X(t[0])}" cy="${Y(t[1])}" r="4" fill="${palette.ink}" stroke="white" stroke-width="1.3"><title>SIM truth (scoring only)</title></circle>`;
    if(p){const x=X(p[0]),y=Y(p[1]);g+=`<path d="M${x-5},${y-5}l10,10m0,-10l-10,10" fill="none" stroke="${palette.gold}" stroke-width="2.4"><title>Position report</title></path>`;}
    g+='</g>';g+=`<line x1="${L}" x2="${w-R}" y1="${h-B}" y2="${h-B}" stroke="#aebbc0"/><line x1="${L}" x2="${L}" y1="${T}" y2="${h-B}" stroke="#aebbc0"/><text x="${w-R}" y="${h-1}" text-anchor="end" fill="${palette.muted}" font-size="10">North (m)</text><text transform="translate(10 ${T+(h-T-B)/2}) rotate(-90)" text-anchor="middle" fill="${palette.muted}" font-size="10">East (m)</text>`;
    if(refused)g+=`<text x="${L+(w-L-R)/2}" y="${T+12}" text-anchor="middle" font-size="11" fill="${palette.muted}">No admissible enclosure</text>`;
    host.innerHTML=g+'</svg>';
  }
  function range(){
    const r=current('range'),s=dataset('range'),{p,t}=coords(r),ranges=[r.r0,r.r1,r.r2,r.r3];
    const boxes=[{b:rectM(r.box),color:palette.teal,label:'Computed range enclosure',fill:.12}];
    map('range-overview',{p,t,boxes,overview:true,selected:state.range.anchor,ranges});map('range-detail',{p,t,boxes,refused:!r.box});
    const ab=$('anchor-buttons');ab.innerHTML='';ranges.forEach((v,i)=>{const b=document.createElement('button');b.type='button';b.textContent=`A${i+1} ${v==null?'—':fmt(v/100,2)+' m'}`;b.className=i===state.range.anchor?'active':'';b.setAttribute('aria-pressed',String(i===state.range.anchor));b.addEventListener('click',()=>{state.range.anchor=i;range();});ab.append(b);});
    const a=anchors[state.range.anchor],v=ranges[state.range.anchor];text('range-measurement',v==null?`A${state.range.anchor+1}: no usable range at this epoch.`:`A${state.range.anchor+1} at (${a[0]}, ${a[1]}) m · observed distance ${fmt(v/100,2)} m ± 0.10 m; the dashed circle shows its measured center radius.`);
    text('range-error',meter(r.e));text('range-bound',r.lo==null?'Unavailable':`${fmt(Math.sqrt(r.lo)/100,2)}–${fmt(Math.sqrt(r.hi)/100,2)} m`);text('range-bound-squared',r.lo==null?'':`Squared limits: ${r.lo.toLocaleString()}–${r.hi.toLocaleString()} cm²`);
    $('range-verdict').innerHTML=verdictHTML(r.verdict,r.e);text('range-reason',reasonNames[r.reason]||r.reason);$('range-prior').innerHTML=reportState(r.prior,r.e);$('range-both').innerHTML=reportState(r.both,r.e);$('range-ls').innerHTML=reportState(r.ls,r.e);
    text('box-equation',r.box?`North [${r.box[0]}, ${r.box[1]}] cm × East [${r.box[2]}, ${r.box[3]}] cm; min² = ${r.lo.toLocaleString()} cm², max² = ${r.hi.toLocaleString()} cm².`:'No rectangle returned for this observation.');
    let note='Every feasible position is inside the rectangle if the declared ranges and frame are valid. The farthest and nearest distances determine the conditional verdict.';
    if(r.verdict==='refused')note='The required reference is missing or its independence is not declared. No geometric error verdict is available.';
    else if(s.arm==='hidden_shared'&&r.annuli===false)note=r.verdict==='certified_within'&&r.e>2?'The rectangle and report agree, but both use the hidden displaced frame. This Within verdict is wrong in the fixed world; the theorem’s reference assumption is false.':'The hidden frame has displaced the virtual range reference. The actual world position is outside its stated range allowances.';
    else if(r.e>2&&r.verdict==='certified_outside')note='Even the nearest point of the enclosure is more than 2 m from the report after allowing for rounding. The independent reference excludes this position without using simulator truth.';
    else if(r.verdict==='certified_within')note='The entire bounded rectangle lies close enough to the report under the declared allowances. A point estimate alone does not establish that fact.';
    text('range-annotation',note);
  }
  function degraded(){
    const r=current('degraded'),s=dataset('degraded'),{p,t}=coords(r);
    const boxes=[{b:rectM(r.ubox),color:palette.gray,label:'Acquisition box',dash:true,visible:$('show-old').checked},{b:rectM(r.sbox),color:palette.blue,label:'Speed-only present box',dash:true,visible:$('show-speed').checked},{b:rectM(r.fbox),color:palette.teal,label:'Fused present box',fill:.12,visible:$('show-fused').checked}];
    map('degraded-map',{p,t,boxes,refused:!r.sbox&&!r.fbox});text('deg-reported',ms(r.reported));text('deg-clock-bound',ms(r.clock));text('deg-upper',ms(r.upper));text('deg-anchor',r.anchor==null?'Unavailable':`${r.anchor} cm`);text('deg-frame',r.offset?`(${r.offset[0]}, ${r.offset[1]}) ± ${r.frame} cm`:'Unavailable');
    const odomNames={paired:'Paired, bounded',synchronous:'Same time',speed_fallback:'Unavailable; speed only',unavailable:'Unavailable'};text('deg-odom',odomNames[r.odom]||r.odom);text('deg-error',meter(r.e));
    $('deg-decisions').innerHTML=cls('Speed-only witness',verdictHTML(r.sv,r.e))+cls('Fused witness',verdictHTML(r.fv,r.e))+cls('Prior + fused',reportState(r.both,r.e))+cls('LS point',reportState(r.ls,r.e));
    text('speed-detail',r.reach==null?'No valid present-time speed enclosure is available.':`The upper age gives a component reach of ${r.reach} cm. Widen Q by that amount on every side.`);
    const btext=r.fhi==null?'No admissible fused distance bound.':`Exact farthest squared distance: ${r.fhi.toLocaleString()} cm² (${fmt(Math.sqrt(r.fhi)/100,2)} m before rounding reserve).`;
    text('fused-detail',r.odom==='speed_fallback'?`No matched relative observation. The fused witness falls back to the speed box. ${btext}`:`For the paired displacement model, each relative component is bounded within 6 cm. ${btext}`);
    let note='The bounds are transported from acquisition to comparison time. The declared clock, range, anchor, motion and frame assumptions must hold.';
    if(!r.translation)note='A rotated reference is outside this translation-only implementation. The witness refuses rather than assuming the axes agree.';
    else if(!r.trust)note='The shared translation is disclosed. The witness refuses the untrusted frame.';
    else if(s.arm==='frame_hidden'&&!r.frameok)note=r.fv==='certified_within'&&r.e>2?'The hidden shared frame makes the fused box look reassuring at the wrong position. Tighter motion information cannot repair an undisclosed absolute translation.':'The reference frame is falsely declared trustworthy. The computed box is not a warranted world-position enclosure.';
    else if(s.arm==='frame_audited'&&r.frame>0)note='An independently observed translation with a declared error bound corrects the same range stream. The witness now compares positions in the required world frame.';
    else if(s.arm==='anchor_underdeclared'&&!r.anchorok)note=r.contained===false?'The declared anchor allowance is false, and the enclosure misses the true position, even if the binary decision happens to be right.':'The declared anchor allowance is false. This observation may be classified correctly, but the nominal range promise is not established.';
    else if(r.odom==='speed_fallback')note='Without a matched relative observation the calculation falls back to the speed enclosure. It may reject a hazardous report or remain inconclusive; no displacement is invented.';
    else if(r.sv==='inconclusive'&&r.fv==='certified_within')note='The speed allowance alone is too broad. A separate, paired displacement measurement narrows the present-time enclosure enough to accept this position.';
    text('deg-annotation',note);
    for(const b of document.querySelectorAll('[data-case]'))b.classList.toggle('active',b.dataset.case===state.degraded.id);
  }
  function coverage(){const host=$('coverage');host.innerHTML=ARCHIVE.coverage.map(g=>{let rows='';for(const [k,label] of [['prior','Prior'],['speed','Speed bound'],['fused','Fused bound'],['prior_fused','Prior + fused'],['ls','LS point']]){const v=g.totals[k];rows+=`<div class="bar-row"><span>${label}</span><div class="track" role="img" aria-label="${v.good} healthy and ${v.bad} hazardous accepted out of 345"><div class="good" style="width:${v.good/345*100}%"></div><div class="bad" style="width:${v.bad/345*100}%"></div></div><span class="bar-value">${v.good} / ${v.bad}</span></div>`;}return `<div class="coverage-group"><div class="coverage-condition">${g.label}</div><div class="coverage-bars">${rows}</div></div>`;}).join('');}
  for(const k of ['pilot','range','degraded'])setupSelect(k);
  document.querySelectorAll('[data-step]').forEach(b=>b.addEventListener('click',()=>{const k=b.dataset.step;stop(k);setIndex(k,state[k].i+Number(b.dataset.dir));}));
  document.querySelectorAll('[data-play]').forEach(b=>b.addEventListener('click',()=>play(b.dataset.play)));
  for(const id of ['predict-yes','predict-no'])$(id).addEventListener('click',()=>{state.pilot.truth=true;pilot();});
  $('truth-toggle').addEventListener('click',()=>{state.pilot.truth=!state.pilot.truth;pilot();});
  $('pilot-jump').addEventListener('click',()=>{stop('pilot');setIndex('pilot',76);});$('range-jump').addEventListener('click',()=>{stop('range');setIndex('range',76);});
  document.querySelectorAll('[data-case]').forEach(b=>b.addEventListener('click',()=>{stop('degraded');state.degraded.id=b.dataset.case;$('degraded-case').value=b.dataset.case;setIndex('degraded',76);}));
  for(const id of ['show-old','show-speed','show-fused'])$(id).addEventListener('change',degraded);
  const board={i:76,timer:null};
  function boardSet(){const id=$('board-case').value;return [...ARCHIVE.range.sets,...ARCHIVE.degraded.sets].find(s=>s.id===id);}
  function boardRender(){
    const set=boardSet(),r=set.rows[board.i],host=$('board-track'),w=440,h=156,L=30,R=10,T=14,B=28;
    const points=set.rows.flatMap(s=>[[s.x,s.y],[s.px,s.py]]).filter(point);
    const xmin=Math.min(...points.map(p=>p[0]))-5,xmax=Math.max(...points.map(p=>p[0]))+5;
    const ymin=Math.min(...points.map(p=>p[1]))-5,ymax=Math.max(...points.map(p=>p[1]))+5;
    const scale=Math.min((w-L-R)/(xmax-xmin),(h-T-B)/(ymax-ymin));
    const X=x=>L+(w-L-R)/2+(x-(xmin+xmax)/2)*scale,Y=y=>T+(h-T-B)/2-(y-(ymin+ymax)/2)*scale;
    const y0=(ymin+ymax)/2-(h-T-B)/2/scale,y1=(ymin+ymax)/2+(h-T-B)/2/scale;
    let g=`<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Equal scale north and east, recorded simulator positions and position reports through the selected observation"><rect x="${L}" y="${T}" width="${w-L-R}" height="${h-T-B}" fill="#f8faf9" stroke="#dce5e5"/>`;
    for(let n=Math.ceil(xmin/20)*20;n<=xmax;n+=20)g+=`<line x1="${X(n)}" y1="${T}" x2="${X(n)}" y2="${h-B}" stroke="#e0e7e7"/><text x="${X(n)}" y="${h-B+10}" text-anchor="middle" font-family="Arial" font-size="9" fill="#65757b">${n}</text>`;
    for(let n=Math.ceil(y0/10)*10;n<=y1;n+=10)g+=`<line x1="${L}" y1="${Y(n)}" x2="${w-R}" y2="${Y(n)}" stroke="#e0e7e7"/><text x="${L-4}" y="${Y(n)+3}" text-anchor="end" font-family="Arial" font-size="9" fill="#65757b">${n}</text>`;
    const path=(a,b)=>{let d='',valid=false;for(const s of set.rows.slice(0,board.i+1)){const p=[s[a],s[b]];if(!point(p)){valid=false;continue;}d+=`${valid?'L':'M'}${X(p[0]).toFixed(2)},${Y(p[1]).toFixed(2)} `;valid=true;}return d;};
    g+=`<path d="${path('x','y')}" fill="none" stroke="#334b55" stroke-width="2"/><path d="${path('px','py')}" fill="none" stroke="#ba8b43" stroke-width="2" stroke-dasharray="4 3"/>`;
    if(point([r.x,r.y])&&point([r.px,r.py]))g+=`<line x1="${X(r.x)}" y1="${Y(r.y)}" x2="${X(r.px)}" y2="${Y(r.py)}" stroke="#b54b32" stroke-width="1.5" stroke-dasharray="3 2"/><circle cx="${X(r.x)}" cy="${Y(r.y)}" r="4" fill="#334b55" stroke="white" stroke-width="1"/><path d="M${X(r.px)-4},${Y(r.py)-4}l8,8m0,-8l-8,8" stroke="#ba8b43" stroke-width="2"/>`;
    g+=`<text x="${L}" y="10" font-family="Arial" font-size="10" fill="#65757b">East (m)</text><text x="${w-R}" y="${h-B+20}" text-anchor="end" font-family="Arial" font-size="9" fill="#65757b">North (m)</text><line x1="${L}" x2="${L+13}" y1="${h-5}" y2="${h-5}" stroke="#334b55" stroke-width="2"/><text x="${L+17}" y="${h-2}" font-size="9" font-family="Arial" fill="#65757b">SIM truth</text><line x1="${L+73}" x2="${L+86}" y1="${h-5}" y2="${h-5}" stroke="#ba8b43" stroke-width="2" stroke-dasharray="3 2"/><text x="${L+90}" y="${h-2}" font-size="9" font-family="Arial" fill="#65757b">Position report</text></svg>`;
    host.innerHTML=g;$('board-time').value=board.i;text('board-clock',`${fmt(r.t,1)} s`);text('board-error',meter(r.e));$('board-verdict').innerHTML=verdictHTML(r.verdict||r.fv,r.e);
  }
  function boardStop(){if(board.timer){clearInterval(board.timer);board.timer=null;}$('board-play').setAttribute('aria-pressed','false');$('board-play').setAttribute('aria-label','Play flight replay');$('board-play').innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5l12 7-12 7z"/></svg>';}
  $('board-time').addEventListener('input',()=>{boardStop();board.i=Number($('board-time').value);boardRender();});
  $('board-case').addEventListener('change',()=>{boardStop();boardRender();});
  $('board-play').addEventListener('click',()=>{if(board.timer){boardStop();return;}if(board.i>=114)board.i=0;boardRender();$('board-play').setAttribute('aria-pressed','true');$('board-play').setAttribute('aria-label','Pause flight replay');$('board-play').innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h4v14H7zM14 5h4v14h-4z"/></svg>';board.timer=setInterval(()=>{if(board.i>=114){boardStop();return;}board.i++;boardRender();},160);});
  document.querySelectorAll('[data-road-node]').forEach(a=>a.addEventListener('click',()=>{const id=a.dataset.roadNode;boardStop();$('board-case').value=id;board.i=76;boardRender();const k=a.hash==='#geometry'?'range':a.hash==='#time'?'degraded':null;if(k){stop(k);state[k].id=id;$(k+'-case').value=id;setIndex(k,76);}}));
  coverage();boardRender();for(const k of ['pilot','range','degraded'])render(k);
  let pending;window.addEventListener('resize',()=>{clearTimeout(pending);pending=setTimeout(()=>{for(const k of ['pilot','range','degraded'])render(k);},100);});
  window.addEventListener('pagehide',()=>{boardStop();for(const k of ['pilot','range','degraded'])stop(k);});
})();
