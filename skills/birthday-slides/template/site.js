"use strict";
/* THEME, SHOW (slides, pieces, timed effects), PHOTOS, VIDEOS and TUNES come from show.js, written by scripts/build.py */
const COLORS=THEME.colors,BEAT=.5,PRE=.8,$=s=>document.querySelector(s),stage=$("#stage"),calm=matchMedia("(prefers-reduced-motion: reduce)").matches;
const px=(n,o)=>{for(const k in o){const v=o[k];n.style[k]=typeof v=="number"&&!/opacity|lineHeight|zIndex|flexGrow/.test(k)?v+"px":v}return n},mk=(tag,cls="",o={})=>{const n=document.createElement(tag);n.className=cls;return px(n,o)};

/* === FIT: the 16:9 stage fills any screen; held upright, a phone gets the stage, a big caption and the buttons below it === */
/* TOUCH: on phones and tablets the stage is laid out at its real size (zoom). Drawing it at 1920 wide and shrinking it (scale) makes an iPhone keep every layer at 1920 x 3, and turning the phone then runs it out of memory. */
const TOUCH=matchMedia("(pointer:coarse)").matches,PHONE=TOUCH&&Math.min(screen.width,screen.height)<620,file=f=>"assets/"+(PHONE&&f.endsWith(".webp")?"m/":"")+f,box=mk("div","box");stage.before(box);box.append(stage);
/* turn: an iPhone page cannot go full screen, so held upright the show itself can lie on its side and fill the screen */
let turn90=false;function fit(){const w=innerWidth,h=innerHeight,tall=h>w*1.05;if(!tall)turn90=false;const port=tall&&!turn90,K=turn90?Math.min(h/1920,w/1080):Math.min(w/1920,h/1080),y=port?Math.max(0,(h-1080*K)*.36):(h-1080*K)/2;
  box.style.transform=turn90?`translate(${(w+1080*K)/2}px,${(h-1920*K)/2}px) rotate(90deg)`:`translate(${(w-1920*K)/2}px,${y}px)`;let z=TOUCH;if(z){stage.style.zoom=K;z=Math.abs(box.offsetWidth-1920*K)<4}/* no zoom in this browser: shrink it instead */if(!z){stage.style.zoom="";stage.style.transform=`scale(${K})`}
  document.body.classList.toggle("port",port);document.body.classList.toggle("turn",turn90);document.body.style.setProperty("--below",y+1080*K+"px")}
/* some phones report the old size for a moment after turning, so measure again */
let refit;addEventListener("resize",()=>{fit();clearTimeout(refit);refit=setTimeout(fit,350)});fit();

/* === BUILD === */
const slides=SHOW.map((s,si)=>{
  const el=mk("section","slide"),E=[];el.setAttribute("aria-label",s.name);
  for(const e of s.els){
    const o=mk("div","el "+e.k,e.k=="group"?{}:{left:e.x,top:e.y,width:e.w,height:e.h}),i=mk("div","in",{rotate:(e.r||0)+"deg"});let n=null;o.append(i);
    if(e.k=="group"){e.of.forEach(k=>i.append(E[k].o));const a=s.els[e.of[0]];o.style.transformOrigin=`${a.x+a.w/2}px ${a.y+a.h/2}px`}
    if(e.k=="img"||e.k=="video"){n=mk(e.k,e.f?"":"fill");if(e.k=="img"){n.alt=e.alt;n.decoding="sync";if(e.pos)n.style.objectPosition=e.pos}else{n.playsInline=true;n.preload="none";n.muted=!e.vol;n.volume=e.vol}
      const rad=e.s=="oval"?"50%":"0";if(e.f){const f=mk("div","frame",{inset:-e.f/2,border:`${e.f}px solid #${e.c}`,borderRadius:rad});f.append(n);i.append(f)}else i.append(n);
      if(e.k=="video"){const b=mk("button","vid");b.setAttribute("aria-label","Play the whole video");b.onclick=v=>{if(t<s.fx.find(f=>f.fx=="play").at)return;v.stopPropagation();if(performance.now()-swiped>400)openPic(VIDEOS.findIndex(x=>x.s==e.full))};i.append(b)}}
    if(e.k=="cover")i.append(mk("div","fill",{background:"#"+e.c,opacity:e.a}));
    if(e.k=="text"||e.k=="label"){n=mk("div","t"+(e.k=="label"?" lab":""),{fontSize:e.z,color:"#"+e.c,fontFamily:`var(--${e.font})`,lineHeight:e.sp*(e.font=="big"?1.14:1.5),background:e.fill?"#"+e.fill:"",borderRadius:e.rad||0,textShadow:e.sh?"0 6px 14px #1a0511aa":"none"});if(e.al==1)n.style.justifyContent="flex-start";n.textContent=e.t;i.append(n)}
    E.push({o,i,n,e});el.append(o)}
  /* anything with an entrance starts hidden and stays hidden until its effect runs, whatever the browser does with old animations */
  let see=null;if(s.button){see=mk("button","see");see.textContent="See every photo";see.onclick=v=>{v.stopPropagation();openGal()};el.append(see)}
  stage.append(el);return {el,E,s,see,anims:[],ok:null}});
const COMES=/fade|pop|rise|drop/;function hideAll(S){for(const f of S.s.fx)if(f.fx=="out")S.E[f.e].o.style.opacity="";for(const f of S.s.fx)if(COMES.test(f.fx))S.E[f.e].o.style.opacity=0}slides.forEach(hideAll);

/* === LOADING: this slide and the next few, never everything at once === */
function load(i){const S=slides[i];if(!S)return Promise.resolve();if(S.p)return S.p;const J=[],bg=new Image;bg.src=file(`bg_${S.s.bg}.svg`);J.push(bg.decode().catch(()=>{}).then(()=>S.el.style.backgroundImage=`url("${bg.src}")`));
  for(const {n,e} of S.E){if(e.k=="img"){n.src=file(e.src);J.push(n.decode().catch(()=>{}))}if(e.k=="video"){n.poster="assets/"+e.poster;n.preload="auto";n.src="assets/"+e.src}}
  if(S.s.song)audio("song");
  const p=S.p=Promise.race([Promise.all(J),new Promise(r=>setTimeout(r,12000))]).then(()=>{if(S.p==p)S.ok=true});return p}
/* let go of the pictures and clips of slides far from this one */
function trim(){if(jump<0)slides.forEach((S,i)=>{if(!S.p||Math.abs(i-cur)<(TOUCH?2:4))return;S.p=S.ok=null;S.el.style.backgroundImage="";for(const{n,e}of S.E)if(e.k=="img"||e.k=="video"){n.removeAttribute("src");if(e.k=="video")n.load()}})}

/* === TEXT: phones without the PC's fonts use web fonts, so shrink anything that would spill and re-space the lyrics === */
function fitText(){stage.classList.add("measure");const width=n=>{const r=document.createRange(),o=n.closest(".el");r.selectNodeContents(n);return r.getBoundingClientRect().width/o.getBoundingClientRect().width*parseFloat(o.style.width)};
  for(const S of slides){for(const {n,e} of S.E)if((e.k=="text"||e.k=="label")&&e.li==null){n.style.fontSize=e.z+"px";const w=width(n),max=e.k=="label"?e.w-36:e.w;if(w>max)n.style.fontSize=e.z*max/w+"px"}
    const L={};for(const x of S.E)if(x.e.li!=null)(L[x.e.li]??=[]).push(x);let at=0;
    for(const k in L){const ws=L[k].filter((_,i)=>i%2==0),gap=ws[0]?.e.z*.27,W=ws.map(x=>width(x.n)),tot=W.reduce((a,b,i)=>a+b+(ws[i].e.sp2?gap:0),0);let X=960-tot/2;ws.forEach((x,i)=>{for(const q of[L[k][2*i],L[k][2*i+1]])px(q.o,{left:X,width:W[i]+10});S.s.sing[at++][1]=X+W[i]/2;X+=W[i]+(x.e.sp2?gap:0)})}}stage.classList.remove("measure")}

/* === SOUND: a playlist of carols, small effects, and a gentle note for each new piece === */
let ctx=null,music,duck,muted=false,beds=[],mood="",turn=0,until=1/0,song=null;const bufs={};
function audio(n){if(!ctx)return Promise.resolve();return bufs[n]??=fetch(`assets/${n}.mp3`).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).then(b=>ctx.decodeAudioData(b)).catch(()=>{delete bufs[n]})}
/* "playback": without it an iPhone on silent plays no music */
function sound(){if(navigator.audioSession)navigator.audioSession.type="playback";const C=window.AudioContext||window.webkitAudioContext;if(!C)return;ctx=new C;music=ctx.createGain();music.gain.value=.8;duck=ctx.createGain();duck.connect(music).connect(ctx.destination);ctx.resume()}
const ramp=(g,v,s)=>{const t=ctx.currentTime;g.cancelScheduledValues(t);g.setTargetAtTime(v,t,s)};
/* the music is a playlist of short carols, some jolly, some soft. Each fades into the next before it ends, so nothing repeats until all have played. */
const LISTS={},pos={jolly:0,soft:0};for(const k in TUNES)(LISTS[TUNES[k][1]]??=[]).push(k);for(const m of["jolly","soft"])LISTS[m]??=LISTS.jolly||LISTS.soft;const upNext=m=>"m_"+LISTS[m][pos[m]%LISTS[m].length];
function bed(m){if(ctx&&LISTS[m]&&mood!=m){mood=m;spin()}}
async function spin(){const my=++turn,n=upNext(mood);pos[mood]++;until=1/0;const b=await audio(n);if(my!=turn)return;if(!b){until=ctx.currentTime+3;return}
  const src=ctx.createBufferSource(),g=ctx.createGain(),first=!beds.length;src.buffer=b;g.gain.value=0;src.connect(g).connect(duck);src.start();ramp(g.gain,1,first?.2:.5);until=ctx.currentTime+TUNES[n.slice(2)][0]-1;
  for(const o of beds){ramp(o.g.gain,0,.5);o.src.stop(ctx.currentTime+3.5)}beds=[{src,g}];
  const keep=TOUCH?[n,upNext(mood)]:[n,upNext("jolly"),upNext("soft")];keep.forEach(audio);for(const k in bufs)if(k.startsWith("m_")&&!keep.includes(k))delete bufs[k]}
async function sfx(n,v=.55){const b=await audio("fx_"+n);if(!b)return;const s=ctx.createBufferSource(),g=ctx.createGain();s.buffer=b;g.gain.value=v;s.connect(g).connect(music);s.start()}
let note=0,noted=0;function chime(){if(!ctx||ctx.currentTime-noted<.5)return;noted=ctx.currentTime;const f=[784,1046.5,1318.5,1174.7,1568][note++%5],t=noted;for(const[m,v]of[[1,.07],[3,.018]]){const o=ctx.createOscillator(),g=ctx.createGain();o.frequency.value=f*m;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.008);g.gain.exponentialRampToValueAtTime(.0001,t+1.1/m**.5);o.connect(g).connect(music);o.start(t);o.stop(t+1.2)}}
async function sing(){const b=await audio("song");if(!b||!SHOW[cur].song||t>2)return;song={src:ctx.createBufferSource(),g:ctx.createGain(),t0:ctx.currentTime-t};song.src.buffer=b;song.src.connect(song.g).connect(music);song.src.start(0,t)}
function hush(){if(song){ramp(song.g.gain,0,.12);song.src.stop(ctx.currentTime+.6);song=null}}
let level=1;function mix(){if(!ctx)return;if(LISTS[mood]&&ctx.currentTime>until)spin();const v=[...document.querySelectorAll("video")].filter(v=>!v.paused&&!v.ended);const want=song?0:v.some(x=>!x.muted)?.14:v.length?.35:1;if(want!=level){level=want;ramp(duck.gain,want,want?.25:.12)}}
function mute(){muted=!muted;if(ctx)ramp(music.gain,muted?0:.8,.08);$("#mute").setAttribute("aria-pressed",muted);$("#mute").classList.toggle("on",muted);$("#slash").setAttribute("visibility",muted?"visible":"hidden");$("#mutet").textContent=$("#gmute").textContent=muted?"Unmute music":"Mute music"}

/* === THE SHOW: t is the time inside the current slide. Click mode stops at the end of each piece; autoplay runs on. === */
let cur=-1,prev=-1,t=0,tt=0,fi=0,step=0,queued=false,closing=-1,playing=false,mode="click",speed=1,back=false,last=0,idle=0,puffs=false;
function reset(S){for(const a of S.anims)a.cancel();S.anims=[];hideAll(S);for(const{n,e}of S.E)if(e.k=="video"){n.pause();if(n.readyState)n.currentTime=0}S.see?.classList.remove("on")}
function run(S,f){const lag=t-f.at;
  if(f.fx=="sfx"){if(lag<.3){if(f.n.startsWith("cap:"))$("#cap").textContent=f.n.slice(4);else sfx(f.n)}return}
  if(f.fx=="emit"){if(lag<.3){if(f.k=="puff")puff();else if(f.k=="confetti")cannon(80+f.n*4)}return}
  const{o,i,n,e}=S.E[f.e],pic=e.f||e.k=="group",go=(x,k,d,o2={})=>{const a=x.animate(k,{fill:"forwards",duration:d*1e3,...o2});a.playbackRate=Math.max(1,rate());a.currentTime=Math.min(lag,o2.iterations==Infinity?lag:d*(o2.iterations||1))*1e3;if(!playing)a.pause();S.anims.push(a);return a},
    /* once an entrance is over, keep its result and drop the animation: a finished one still holds a layer of memory */
    done=(a,v)=>a.onfinish=()=>{const k=S.anims.indexOf(a);if(k<0)return;S.anims.splice(k,1);o.style.opacity=v;a.cancel()};
  if(/fade|pop|rise|drop/.test(f.fx)&&e.li==null){if(lag<.3)chime();const x=e.k=="group"?null:e;if(x&&(x.k=="text"||x.k=="label")&&!S.s.song)$("#cap").textContent=x.t.replace(/\n/g," ")}
  if(f.fx=="fade"||calm&&/pop|rise|drop/.test(f.fx))done(go(o,{opacity:[0,1]},f.d,{easing:"ease-out"}),1);
  else if(f.fx=="out")done(go(o,{opacity:[1,0]},f.d),0);
  else if(f.fx=="pop")done(go(o,[{opacity:0,transform:pic?"translateY(60px) rotateX(24deg) scale(.7)":"scale(.6)"},{opacity:1,offset:.35},{opacity:1,transform:"none"}],f.d*1.35,{easing:"cubic-bezier(.2,1.25,.4,1)"}),1);
  else if(f.fx=="rise"||f.fx=="drop")done(go(o,[{opacity:1,transform:`translateY(${f.fx=="rise"?1100-e.y*.6:-1100}px)`},{opacity:1,transform:"none"}],f.d,{easing:"cubic-bezier(.1,.7,.2,1)"}),1);
  else if(f.fx=="scale")go(i,{scale:[1,f.p]},f.d,{iterations:f.rep?f.rep*(f.rev?2:1):Infinity,direction:f.rev?"alternate":"normal",easing:"ease-in-out"});
  else if(f.fx=="path")go(o,{translate:["0px 0px",`${f.to[0]*1920}px ${f.to[1]*1080}px`]},f.d,{easing:"cubic-bezier(.45,.05,.55,.95)"});
  else if(f.fx=="play"){n.currentTime=!back&&lag<(n.duration||99)?Math.max(0,lag):0;if(playing)roll(n)}}
const roll=v=>v.play().catch(()=>{v.muted=true;v.play().catch(()=>{})});
function fire(){const S=slides[cur],F=S.s.fx;while(fi<F.length&&F[fi].at<=t+1e-6)run(S,F[fi++]);if(S.see&&t>=S.s.button)S.see.classList.add("on")}
function settle(){if(prev>=0&&prev!=cur){slides[prev].el.classList.remove("active");reset(slides[prev])}prev=-1;px(slides[cur].el,{transform:"",opacity:"",zIndex:""});L.style.visibility=R.style.visibility="hidden";flash.style.opacity=0}
/* put slide n on screen; `at` = piece to show as already finished (used when going back) */
function enter(n,at=-1){if(cur>=0&&cur!=n){settle();prev=cur}const S=slides[n],same=cur==n;hush();reset(S);cur=n;fi=0;queued=false;closing=-1;back=at>=0;step=Math.max(0,at);t=back?S.s.pieces[at][1]:0;tt=same?99:0;
  if(!same)S.el.prepend(SN[sn^=1].n);S.el.classList.add("active");$("#cap").textContent="";fire();if(same)settle();else transition();if(S.s.song&&!back)sing();bed(S.s.bed);(TOUCH?[0,1]:[0,1,2,3]).forEach(k=>load(n+k));save(n);$("#line i").style.transform=`scaleX(${(n+1)/SHOW.length})`}
function leave(){const n=cur+1;if(n>=SHOW.length||closing>=0)return;if(!slides[n].ok){load(n).then(()=>{if(cur==n-1&&closing<0)leave()});return}
  if(tt<SHOW[cur].td)settle();if(!calm&&/doors|curtains/.test(SHOW[n].trans))closing=0;else enter(n)}
function next(){if(!started)return;if(!playing||ctx&&ctx.state!="running")play(true);if(closing>=0)return;const s=SHOW[cur],P=s.pieces;
  if(mode=="auto"){if(s.hold)openGal();else leave();return}
  const lim=P[step][1];if(t<lim-.01){if(lim-t>2){t=lim;hush();fire()}else queued=true;return}
  if(step<P.length-1){step++;back=false;t=Math.max(t,P[step][0]-.02);fire()}else if(s.hold)openGal();else leave()}
function prior(){if(!started)return;if(!playing)play(true);closing=-1;if(prev>=0)settle();L.style.visibility=R.style.visibility="hidden";
  if(mode=="auto")return enter(t>2.5||!cur?cur:cur-1);if(step>0)enter(cur,step-1);else if(cur>0)enter(cur-1,SHOW[cur-1].auto?0:SHOW[cur-1].pieces.length-1)}
function setMode(m){mode=m;const s=SHOW[cur];if(s&&m=="click"){step=s.pieces.findIndex(p=>p[1]>=t-.01);if(step<0)step=s.pieces.length-1}document.body.classList.toggle("auto",m=="auto");$("#mode").classList.toggle("on",m=="auto");$("#mode").setAttribute("aria-pressed",m=="auto");$("#mode span").textContent=m=="auto"?"Autoplay on":"Autoplay";if(m=="auto"&&!playing)play(true)}
function play(on){playing=on;document.body.classList.toggle("paused",!on);const S=slides[cur];if(S){for(const a of S.anims)if(a.playState!="finished")on?a.play():a.pause();for(const f of S.s.fx)if(f.fx=="play"&&f.at<=t){const v=S.E[f.e].n;if(!on)v.pause();else if(!v.ended)roll(v)}}
  if(ctx){if(on||layers)ctx.resume();else ctx.suspend()}}
/* autoplay speed. Slides with a video or the song keep real time, or the captions and lyrics would drift from the sound. */
const rate=()=>{const s=SHOW[cur];return mode!="auto"||s.song||s.els.some(e=>e.k=="video")?1:speed};
function setSpeed(){const L=[1,1.5,2,.5,.75];speed=L[(L.indexOf(speed)+1)%L.length];$("#speed").textContent=speed+"×";$("#speed").setAttribute("aria-label",`Autoplay speed: ${speed}×`);poke(5000)}
function update(real){const dt=real*rate(),quick=real*Math.max(1,rate());tt+=quick;if(closing>=0){closing+=quick;if(closing>=PRE)enter(cur+1);return}const s=SHOW[cur],lim=mode=="auto"?s.dur:s.pieces[step][1];
  if(t<lim){t=Math.min(lim,t+dt);if(song){const d=ctx.currentTime-song.t0;song.still=d==song.d?song.still+real:0;song.d=d;if(song.still>1)hush();/* a call or lost headphones stopped the sound: go on without it */else{if(Math.abs(d-t)>.05)t=Math.min(lim,Math.max(t-.4,d));if(t>s.song[1])song=null}}fire();idle=0}
  else if(mode=="auto"){if(!s.hold)leave()}else if(s.auto&&step==s.pieces.length-1)leave();else if(queued){queued=false;next()}else idle+=dt}

/* === TRANSITIONS === */
const L=$(".leaf.l"),R=$(".leaf.r"),flash=$("#flash"),ease=p=>p<.5?4*p**3:1-(2-2*p)**3/2;
function leaves(s,shut,open){const cu=s.trans=="curtains";for(const[n,d]of[[L,-1],[R,1]]){n.classList.toggle("cur",cu);n.classList.toggle("d23",s.big);n.querySelector("b").textContent=s.door??"";
  n.style.opacity=s.big&&shut<1?ease(shut):1;n.style.transform=cu?`translateX(${d*(shut<1?1-ease(shut):open)*102}%)`:s.big&&shut<1?"none":`rotateY(${d*(shut<1?(1-ease(shut))*92:open*108)}deg)`;n.style.visibility="visible"}}
function transition(){if(closing>=0)return leaves(SHOW[cur+1],Math.min(.999,closing/PRE),0);if(prev<0){if(tt<SHOW[cur].td&&/doors|curtains/.test(SHOW[cur].trans)&&!back&&!calm&&cur)leaves(SHOW[cur],1,ease(tt/SHOW[cur].td));return}
  const s=SHOW[cur],k=back||calm?"fade":s.trans,td=back?.45:s.td,p=Math.min(1,tt/td),q=ease(p),a=slides[cur].el,b=slides[prev].el;if(p>=1){settle();trim();return}a.style.zIndex=2;
  if(k=="fade")a.style.opacity=q;
  if(k=="doors"||k=="curtains"){a.style.transform=`scale(${1.08-.08*q})`;leaves(s,1,k=="doors"?q:p*p)}
  if(k=="push_up"){b.style.transform=`translateY(${-100*q}%)`;a.style.transform=`translateY(${100-100*q}%)`}
  if(k=="push_left"){b.style.transform=`translateX(${-100*q}%)`;a.style.transform=`translateX(${100-100*q}%)`}
  if(k=="flash"){a.style.opacity=Math.min(1,p*4);flash.style.opacity=(1-p)*.85}}

/* === CANVAS: snow everywhere, confetti, fireworks, lights, the bouncing star === */
const cv=$("#fx"),g=cv.getContext("2d"),Q=Math.min(screen.width,screen.height)<620?.5:1,P=[],rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0];cv.width=1920*Q;cv.height=1080*Q;g.scale(Q,Q);
/* snow, petals or confetti fall behind the photos: they are drawn on a canvas inside the slide, one for the old slide and one for the new */
let sn=0;const SN=[0,1].map(()=>{const n=mk("canvas","fill");n.width=1920*Q;n.height=1080*Q;const x=n.getContext("2d");x.scale(Q,Q);return{n,x}});
const add=o=>{if(P.length<(Q<1?350:800)&&!calm)P.push({age:0,rot:rnd(0,6),vr:rnd(-7,7),c:pick(COLORS),s:rnd(9,20),k:pick("rrcs"),drag:.985,gr:900,...o})},flake=(y=-20)=>{if(!THEME.fall)return;const z=rnd(.4,1.3);add({x:rnd(-100,1920),y,vx:rnd(-20,50)*z,vy:95*z,s:7*z,k:"n",gr:0,drag:1,ttl:16,c:pick(THEME.fallColors)})};
function cannon(n){for(let i=0;i<n;i++){const l=i%2,a=rnd(.9,1.45),v=rnd(900,1900);add({x:l?-20:1940,y:1090,vx:(l?1:-1)*Math.cos(a)*v,vy:-Math.sin(a)*v,ttl:rnd(2.6,4.4)})}}
function firework(x,y){const c=pick(COLORS);for(let i=0;i<60;i++){const a=i/60*6.283,v=rnd(250,520);add({x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,ttl:rnd(.9,1.6),c:i%3?c:"#fff",s:rnd(5,10),k:"c",gr:240,drag:.965})}}
function puff(){for(let i=0;i<50;i++)add({x:rnd(840,1080),y:rnd(250,310),vx:rnd(60,420),vy:rnd(-160,20),gr:-60,ttl:rnd(.6,1.4),s:rnd(6,14),k:"c",c:"#ffe9c8"})}
function star(x,y,r,rot){g.beginPath();for(let i=0;i<10;i++){const a=rot+i*Math.PI/5,q=i%2?r*.46:r;g.lineTo(x+Math.sin(a)*q,y-Math.cos(a)*q)}g.closePath();g.fill()}
const GL={};for(const c of COLORS){const n=document.createElement("canvas");n.width=n.height=108;const x=n.getContext("2d"),G=x.createRadialGradient(54,54,2,54,54,54);G.addColorStop(0,c);G.addColorStop(1,c+"00");x.fillStyle=G;x.fillRect(0,0,108,108);GL[c]=n}
let clock=0;function lights(al){const w=320,pt=u=>{const f=u%1;return 14+248*f*(1-f)};g.globalAlpha=al;g.strokeStyle="#0b3d2e";g.lineWidth=5;g.beginPath();for(let x=0;x<=1920;x+=16)g.lineTo(x,pt(x/w));g.stroke();
  for(let i=0;i<36;i++){const x=27+i*53.3,yy=pt(x/w)+18,c=COLORS[i%5],f=calm?.9:.5+.5*Math.sin(clock*Math.PI/BEAT/2+(i%2)*Math.PI)**1;g.globalAlpha=al;g.fillStyle="#0b3d2e";g.fillRect(x-6,yy-18,12,12);g.globalAlpha=.75*f*al;g.drawImage(GL[c],x-54,yy-50);g.globalAlpha=(.4+.6*f)*al;g.fillStyle=c;g.beginPath();g.ellipse(x,yy+6,10,16,0,0,7);g.fill()}g.globalAlpha=1}
let glow=0;function draw(dt){clock+=dt;g.clearRect(0,0,1920,1080);const s=SHOW[cur],SX=SN.filter((c,i)=>i==sn||prev>=0).map(c=>c.x);for(const x of SX)x.clearRect(0,0,1920,1080);if(playing&&Math.random()<dt*(s.dark?20:9))flake();if(playing&&s.hold&&t>7&&Math.random()<dt*.8)firework(rnd(200,1720),rnd(120,460));
  for(let i=P.length;i--;){const p=P[i];if(playing){p.age+=dt;const d=p.drag**(dt*60);p.vx*=d;p.vy=p.vy*d+p.gr*dt*(p.vy>420?0:1);p.x+=(p.vx+(p.k=="n"?Math.sin(p.age*1.6+p.rot)*26:0))*dt;p.y+=p.vy*dt;p.rot+=p.vr*dt}
    if(p.age>p.ttl||p.y>1130){P.splice(i,1);continue}const al=Math.min(1,(p.ttl-p.age)*2);if(p.k=="n"){for(const x of SX){x.globalAlpha=.9*al;x.fillStyle=p.c;x.beginPath();if(THEME.fall=="petals")x.ellipse(p.x,p.y,p.s*1.3,p.s*.7,p.rot+p.age,0,7);else x.arc(p.x,p.y,p.s*.55,0,7);x.fill()}continue}g.globalAlpha=al;g.fillStyle=p.c;
    if(p.k=="s")star(p.x,p.y,p.s*.75,p.rot);else if(p.k=="r"){g.save();g.translate(p.x,p.y);g.rotate(p.rot);g.scale(1,Math.cos(p.age*9+p.vr));g.fillRect(-p.s*.6,-p.s*.3,p.s*1.2,p.s*.6);g.restore()}else{g.beginPath();g.arc(p.x,p.y,p.s*.5,0,7);g.fill()}}
  g.globalAlpha=1;const on=s.lights&&t>=s.lights.at&&closing<0;glow=Math.max(0,Math.min(1,glow+(on?dt:-dt*3)*1.2));if(glow>0)lights(glow);
  if(s.sing&&song){const W=s.sing,i=W.findLastIndex(w=>w[0]<=t),a=W[i],b=W[i+1],f=W[0];if(i>=0?(b||t<a[0]+1.2):t>f[0]-1){const A=a||[f[0]-1,f[1]-260,f[2]],B=b||[a[0]+1.2,a[1]+60,a[2]],u=Math.min(1,(t-A[0])/(B[0]-A[0])),h=Math.min(120,60+(B[0]-A[0])*90),x=A[1]+(B[1]-A[1])*u,y=A[2]+(B[2]-A[2])*u+8-h*Math.sin(Math.PI*u);g.fillStyle=COLORS[0];star(x,y,34,u*6.28);g.fillStyle="#fff";star(x,y,15,u*6.28)}}}
const more=$("#more");function frame(now){const dt=Math.min(.1,(now-last)/1e3);last=now;if(playing){update(dt);transition();more.classList.toggle("on",mode=="click"&&idle>1.2&&!SHOW[cur].hold)}if(!layers)draw(playing?Math.min(.05,dt):0);mix();requestAnimationFrame(frame)}

/* === GALLERY === */
const ALL=[...VIDEOS.map(v=>({...v,v:1})),...PHOTOS],MON="January February March April May June July August September October November December".split(" ");let at=-1,wasPlaying=false,layers=0;
const when=p=>p.v?p.t:p.d?MON[+p.d.slice(5)-1]+" "+p.d.slice(0,4):"";
function fillGal(){if($("#rows").firstChild)return;const add=(h,L)=>{if(!L.length)return;const a=mk("h3"),r=mk("div","row");a.textContent=h;for(const p of L){const i=ALL.indexOf(p),b=mk("button","tile",{flexGrow:p.w/p.h,flexBasis:`calc(var(--h)*${(p.w/p.h).toFixed(3)})`,aspectRatio:`${p.w}/${p.h}`,background:p.c||""}),m=mk("img");m.loading="lazy";m.decoding="async";m.alt=when(p)?(p.v?"Video: ":"Photo, ")+when(p):"Photo";m.src=`g/${p.s}t.${p.v?"jpg":"webp"}`;b.append(m);if(p.v)b.append(mk("u"));b.onclick=()=>openPic(i);r.append(b)}$("#rows").append(a,r)};
  add("Videos",ALL.filter(p=>p.v));for(const y of[...new Set(PHOTOS.map(p=>p.d.slice(0,4)))].filter(Boolean).sort())add(y,ALL.filter(p=>!p.v&&p.d.startsWith(y)));add("No date, still good",ALL.filter(p=>!p.v&&!p.d))}
/* each layer is a browser-history step, so a phone's back button closes it instead of leaving the site */
function layer(n){hush();layers++;n.hidden=false;history.pushState({layers},"");play(false)}
addEventListener("popstate",()=>{if(!$("#pic").hidden){$("#pic").hidden=true;$("#hold").replaceChildren()}else if(layers){$("#gal").hidden=$("#toc").hidden=true;if(TOUCH)$("#cards").replaceChildren()}else return;layers--;if(!layers){if(jump>=0)go(jump);else if(t<SHOW[cur]?.song?.[1])enter(cur);else if(cur>=0)bed(SHOW[cur].bed);play(true)}});
/* slide to go to once the open layer has closed */
let jump=-1;const go=n=>{jump=n;load(n).then(()=>{jump=-1;if(!layers)enter(n)})};const jumpTo=n=>{if(jump<0){jump=n;history.back()}};
function openToc(){if(layers)return;const C=$("#cards");if(!C.firstChild)SHOW.forEach((s,i)=>{const b=mk("button","card"),m=mk("img"),n=mk("b"),p=s.els.find(e=>e.f&&(e.k=="img"||e.k=="video"));m.loading="lazy";m.alt="";m.src=file(p?p.poster||p.src:`bg_${s.bg}.svg`);n.textContent=s.name;b.append(m,n);b.onclick=()=>jumpTo(i);C.append(b)});
  layer($("#toc"));[...C.children].forEach((b,i)=>i==cur?b.setAttribute("aria-current","true"):b.removeAttribute("aria-current"));C.children[cur]?.scrollIntoView({block:"center"});C.children[cur]?.focus({preventScroll:true})}
function openGal(){if(!$("#gal").hidden)return;fillGal();layer($("#gal"));bed("soft")}
function openPic(i){if(i<0)return;if($("#pic").hidden)layer($("#pic"));at=(i+ALL.length)%ALL.length;const p=ALL[at],n=mk(p.v?"video":"img");if(p.v){n.controls=true;n.playsInline=true;n.poster=`g/${p.s}t.jpg`;n.src=`g/${p.s}.mp4`;n.play().catch(()=>{})}else{n.alt=when(p)||"Photo";n.src=`g/${p.s}.webp`;const nx=ALL[(at+1)%ALL.length];if(!nx.v)new Image().src=`g/${nx.s}.webp`}
  $("#pcap").textContent=[when(p),`${at+1} of ${ALL.length}`].filter(Boolean).join(" · ");const old=$("#hold").firstChild,put=()=>{if(ALL[at]==p&&!$("#pic").hidden)$("#hold").replaceChildren(n)};if(p.v||!old)put();else n.decode().then(put,put)}

/* === CONTROLS === */
/* the bar stays out of the way of the captions: it shows at the start, and when you go to the bottom edge */
let hide;/* hidden by hand (Hide button or H) means hidden until the little handle is tapped */
function tuck(on){document.body.classList.toggle("nobar",on);if(on){document.body.classList.remove("ui");$("#tuck").blur()}else poke(5000)}
function poke(ms=3000){if(document.body.classList.contains("nobar"))return;document.body.classList.add("ui");clearTimeout(hide);hide=setTimeout(()=>document.body.classList.remove("ui"),ms)}
const low=y=>y>innerHeight-Math.max(70,innerHeight*.13);addEventListener("pointermove",e=>{if(e.pointerType=="mouse"&&low(e.clientY))poke()});$("#grip").onclick=()=>{if(turn90){turn90=false;fit()}tuck(false)};$("#tuck").onclick=()=>tuck(true);$("#next").onclick=next;$("#back").onclick=prior;$("#mode").onclick=()=>setMode(mode=="auto"?"click":"auto");$("#speed").onclick=setSpeed;$("#mute").onclick=$("#gmute").onclick=mute;$("#all").onclick=openGal;$("#gclose").onclick=$("#pclose").onclick=()=>history.back();$("#again").onclick=()=>jumpTo(0);$("#list").onclick=openToc;$("#tclose").onclick=()=>history.back();
const D=document.documentElement,fs=()=>{if(document.fullscreenElement)return document.exitFullscreen();if(D.requestFullscreen)return D.requestFullscreen().then(()=>TOUCH&&screen.orientation.lock("landscape")).catch(()=>{});if(document.body.classList.contains("port")){turn90=true;fit();document.activeElement.blur();document.body.classList.remove("ui")}else tuck(true)};$("#full").onclick=fs;$("#pnext").onclick=()=>openPic(at+1);$("#pprev").onclick=()=>openPic(at-1);
let swiped=0,x0=0,y0=0;addEventListener("touchstart",e=>{x0=e.touches[0].clientX;y0=e.touches[0].clientY},{passive:true});
addEventListener("touchend",e=>{const c=e.changedTouches[0],side=turn90&&!layers,X=c.clientX-x0,Y=c.clientY-y0,dx=side?Y:X;if(e.touches.length||Math.abs(dx)<50||Math.abs(dx)<Math.abs(side?X:Y)*1.5||visualViewport?.scale>1.05||e.target.controls&&y0>e.target.getBoundingClientRect().bottom-100)return;swiped=performance.now();if(!$("#pic").hidden)openPic(at+(dx<0?1:-1));else if(!layers)dx<0?next():prior()});
/* click mode: a click brings the next piece. autoplay: a click pauses and resumes. */
$(".deck-viewport").onclick=e=>{if(!started||performance.now()-swiped<400)return;if(matchMedia("(pointer:coarse)").matches&&!document.body.matches(".ui,.port,.nobar,.turn")&&low(e.clientY))return poke(5000);if(mode=="auto"){poke();play(!playing)}else next()};
addEventListener("keydown",e=>{if(!started||e.ctrlKey||e.metaKey||e.altKey)return;const k=e.key,on=e.target.tagName=="BUTTON"&&/^( |Enter)$/.test(k);
  if(!$("#pic").hidden){if(k=="ArrowRight")openPic(at+1);if(k=="ArrowLeft")openPic(at-1);if(k=="Escape")history.back();return}if(layers){if(k=="Escape")history.back();return}if(on)return;
  if(k==" "&&mode=="auto")play(!playing);else if(/^( |Enter|ArrowRight|ArrowDown|PageDown)$/.test(k))next();else if(/^(ArrowLeft|ArrowUp|PageUp|Backspace)$/.test(k))prior();else if(k=="Home")go(0);else if(/^m$/i.test(k))mute();else if(/^f$/i.test(k))fs();else if(/^h$/i.test(k))tuck(!document.body.classList.contains("nobar"));else if(/^a$/i.test(k))setMode(mode=="auto"?"click":"auto");else return;e.preventDefault()});
document.addEventListener("visibilitychange",()=>{if(started&&!document.hidden)awake();if(!started||layers)return;if(document.hidden){wasPlaying=playing;play(false)}else if(wasPlaying)play(true)});

/* === START === */
/* if a phone reloads the page mid-show, the start screen offers the slide you were on (for 10 minutes; not after the last slide) */
function save(n){try{localStorage.at=JSON.stringify([SHOW[n].hold?0:n,Date.now()])}catch{}}
let from=0;try{const[n,w]=JSON.parse(localStorage.at);if(SHOW[n]&&Date.now()-w<6e5)from=n}catch{}
let started=false;const B=[$("#door"),$("#go"),$("#auto")];
if(document.body.classList.contains("port"))$("#hint").textContent="Turn the sound on. Sideways is bigger.";
const fonts=document.fonts?Promise.race([Promise.all(THEME.fonts.map(f=>document.fonts.load(`40px "${f}"`).catch(()=>{}))),new Promise(r=>setTimeout(r,4000))]):Promise.resolve();
Promise.all([load(from),load(from+1),fonts]).then(()=>{fitText();B.forEach(b=>b.disabled=false);$("#load").textContent=from?"Pick up where you left off":THEME.start});
document.fonts?.ready.then(fitText); /* again, in case the web fonts came after the wait */
/* this tap also unlocks the clips that have sound (iPhones mute them otherwise) and keeps the screen from locking mid-show */
const awake=()=>navigator.wakeLock?.request("screen").catch(()=>{});
function begin(m){if(started)return;started=true;sound();awake();for(const S of slides)for(const{n,e}of S.E)if(e.vol)n.load();setMode(m);$("#start").classList.add("go");$("#bar").hidden=$("#grip").hidden=false;for(let i=0;i<70;i++)flake(rnd(0,1080));
  setTimeout(()=>{playing=true;last=performance.now();enter(from);requestAnimationFrame(frame)},550);setTimeout(()=>$("#start").remove(),1500);poke(6000)}
$("#door").onclick=$("#go").onclick=()=>begin("click");$("#auto").onclick=()=>begin("auto");
