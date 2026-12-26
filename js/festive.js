/* Festive theme: Christmas until 31 Dec 2026, New Year on 1 Jan 2027 until 9 PM, then nothing. All times are India time.
   Preview any stage: add ?festive=xmas, ?festive=newyear or ?festive=off to a page address.
   To remove: delete festive.py, js/festive.js, css/festive.css and the festive lines in build.py, season.py and apphome.py. */
(function(){
var T=Date.parse, NY=T('2027-01-01T00:00:00+05:30'), END=T('2027-01-01T21:00:00+05:30'), D=document, H=D.documentElement;
var q=(/[?&]festive=(xmas|newyear|off)/.exec(location.search)||[])[1];
function stage(){if(q)return q==='off'?'':q;var n=Date.now();return n<NY?'xmas':n<END?'newyear':'';}
var S=stage(), F=window.TRTT_FESTIVE={stage:S,strip:function(){},splash:function(){},hero:function(){},app:function(){}};
if(!S)return;
H.classList.add('fx',S==='xmas'?'fx-xmas':'fx-ny');

var FLAKE='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true"><path d="M12 2v20M3.3 7l17.4 10M20.7 7 3.3 17M9.5 3.8 12 6l2.5-2.2M9.5 20.2 12 18l2.5 2.2"/></svg>';
var STAR='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2l2.2 7.8L22 12l-7.8 2.2L12 22l-2.2-7.8L2 12l7.8-2.2z"/></svg>';
var ICON=S==='xmas'?FLAKE:STAR;
var TEXT={xmas:'Merry Christmas & Happy Holidays from The Real Tours and Travels 🎄',newyear:'Happy New Year 2027! Thank you for travelling with us since 1981 ✨'};

/* photo, photo description, small tag, headline, line, button, link, app line */
var SLIDES={xmas:[
 ['h-kashmir','Gulmarg gondola over the snow, Kashmir','Christmas & New Year Getaways','Snow in Gulmarg. Sunshine in Goa. Where to?','','See Kashmir trips','/tours/kashmir-tour-package/','Snow, the gondola and warm evenings on a houseboat','Christmas in Gulmarg'],
 ['h-xgoa','Our Lady of the Immaculate Conception Church, Panaji, Goa','Christmas & New Year Getaways','Spend the festive week in Goa.','Whitewashed churches, sea breeze and long evenings by the beach with the whole family.','See Goa trips','/tours/goa-tour-package/','Whitewashed churches and long evenings by the beach','Festive Week in Goa'],
 ['h-xmarket','Christmas market in the Old Town Square, Prague','Winter in Europe','Walk through Europe’s Christmas markets.','Already have a Schengen visa? We will plan the rest. If not, start early for next winter.','See Europe trips','/tours/europe-tour-package/','Have a Schengen visa? We will plan the rest','Europe’s Winter Markets']
],newyear:[
 ['h-kashmir','Gulmarg gondola over the snow, Kashmir','Happy New Year','Welcome 2027 – where will you go this year?','Mountains, beaches, yatras or a first trip abroad. Pick a place and we will plan it with you.','See holiday packages','/holiday-packages/','Mountains, beaches, yatras or a first trip abroad','Welcome 2027 – where will you go this year?']
]}[S];
var CHIPS=[['Gulmarg','/tours/kashmir-tour-package/'],['Manali','/tours/manali-tour-package/'],['Goa','/tours/goa-tour-package/'],['Dubai','/tours/dubai-tour-package/'],['Europe','/tours/europe-tour-package/']];
var E=function(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;');};
function el(h){var d=D.createElement('div');d.innerHTML=h;return d.firstChild;}

if(location.pathname==='/'&&!H.classList.contains('is-app')){var l=D.createElement('link');l.rel='preload';l.as='image';l.type='image/webp';l.href='/img/'+SLIDES[0][0]+(innerWidth<=900?'-m':'')+'.webp';D.head.appendChild(l);}

/* thin wish strip: above the header on the website, under it in the app (keeps clear of the phone's status bar) */
F.strip=function(){
 var h=D.querySelector('header.site');if(!h||D.getElementById('fxStrip'))return;
 var s=el('<div class="fx-strip" id="fxStrip" role="note">'+ICON+'<span>'+E(TEXT[S])+'</span>'+ICON+'</div>');
 h.parentNode.insertBefore(s,H.classList.contains('is-app')?h.nextSibling:h);
};
/* home slideshow: called just before the slideshow starts, so it counts these slides too */
F.hero=function(){
 var R=D.querySelector('.home-hero'),bg=R&&R.querySelector('.rs-bg'),st=R&&R.querySelector('.rs-stage');if(!st)return;
 bg.querySelectorAll('.on').forEach(function(x){x.classList.remove('on');x.loading='lazy';});st.querySelectorAll('.on').forEach(function(x){x.classList.remove('on');});
 var b0=bg.firstChild,s0=st.firstChild;
 SLIDES.forEach(function(x,i){
  bg.insertBefore(el('<img class="'+(i?'':'on')+'" data-src="/img/'+x[0]+'.webp" alt="'+E(x[1])+'" width="1600" height="1000">'),b0);
  var mid=x[4]?'<span class="rs-line">'+E(x[4])+'</span>':'<div class="fx-chips">'+CHIPS.map(function(c){return '<a href="'+c[1]+'">'+c[0]+'</a>';}).join('')+'</div>';
  st.insertBefore(el('<div class="rs'+(i?'':' on')+'"><span class="rs-tag fx-tag">'+ICON+E(x[2])+'</span><h2>'+E(x[3])+'</h2>'+mid+'<a class="btn gold" href="'+x[6]+'">'+E(x[5])+'</a></div>'),s0);
 });
};
/* app home: called before the app slider starts */
F.app=function(){
 var A=D.getElementById('ahSlider');if(!A)return;var a0=A.firstChild;
 SLIDES.forEach(function(x){A.insertBefore(el('<a class="ah-pc" href="'+x[6]+'"><img src="/img/'+x[0]+'.webp" alt="'+E(x[1])+'" loading="lazy"><em>'+(S==='xmas'?'Festive season':'New Year')+'</em><span><b>'+E(x[8])+'</b><small>'+E(x[7])+'</small><i>'+E(x[5])+' ›</i></span></a>'),a0);});
};

/* ---------- illustrations (all drawn here, muted colours) ---------- */
var C=['#9b3a3f','#d3a5a2','#f4ece4','#8fa79a'];
function pine(x,y,k,col,lit,n){ /* tree standing on x,y */
 var g='<g transform="translate('+x+' '+y+') scale('+k+')"><path d="M-4 0h8v-12h-8z" fill="#6d5752"/>',i,w;
 for(i=0;i<3;i++){w=34-i*8;var b=-10-i*24;g+='<path d="M'+(-w)+' '+b+'Q0 '+(b+7)+' '+w+' '+b+'L0 '+(b-40)+'Z" fill="'+col+'"/><path d="M'+(-w*.42).toFixed(1)+' '+(b-23)+'Q'+(-w*.1).toFixed(1)+' '+(b-15)+' '+(w*.42).toFixed(1)+' '+(b-23)+'L0 '+(b-40)+'Z" fill="#fff" opacity=".85"/>';}
 if(lit)[[-18,-15],[2,-13],[19,-16],[-9,-31],[11,-36],[-5,-55],[7,-62]].forEach(function(p,i){g+='<circle class="fx-tw" style="animation-delay:-'+((i*.7+n)%2.8).toFixed(1)+'s" cx="'+p[0]+'" cy="'+p[1]+'" r="2.9" fill="'+C[i%3]+'"/>';});
 if(lit)g+='<path d="M0-108l2.4 7.6L10-98l-7.6 2.4L0-88l-2.4-7.6L-10-98l7.6-2.4z" fill="#9b3a3f"/>';
 return g+'</g>';
}
function house(x,y,k){return '<g transform="translate('+x+' '+y+') scale('+k+')"><path d="M-26 0v-28h52V0z" fill="#a9605f"/><path d="M14-40v-18h9v26z" fill="#7d5650"/><path d="M-34-26L0-54 34-26z" fill="#fff" stroke="#dfe5e8"/><path d="M-5 0v-16H7V0z" fill="#6d4a47"/><g fill="#fbeee3" class="fx-tw slow"><path d="M-20-20h10v10h-10zM12-20h10v10H12z"/></g><circle cx="1" cy="-21" r="3.4" fill="none" stroke="#3d5a4c" stroke-width="2"/></g>';}
function village(){ /* snowy hills, trees and cottages: 800 x 220, stands on its bottom edge */
 return '<path d="M0 110Q130 40 270 92T540 78 800 110V220H0z" fill="#dde5e9"/>'+pine(70,108,.62,'#93a89d')+pine(116,96,.5,'#a3b5ab')+pine(330,104,.5,'#a3b5ab')+pine(515,92,.52,'#a3b5ab')+pine(700,96,.6,'#93a89d')
 +'<path d="M0 150Q160 92 330 142T640 128 800 150V220H0z" fill="#ecf1f3"/>'+house(215,132,.8)+house(590,136,.9)+pine(155,140,.8,'#5f7d6d')+pine(275,142,.66,'#6f8b7c')+pine(660,138,.74,'#5f7d6d')+pine(530,140,.6,'#6f8b7c')
 +'<path d="M0 182Q200 138 400 178T800 182V220H0z" fill="#fff"/>'+pine(48,190,1.12,'#3d5a4c',1,.3)+pine(400,186,.86,'#466656',1,1.1)+pine(750,190,1.16,'#3d5a4c',1,1.9);
}
function burst(x,y,w,col,d){var g='',i,a;for(i=0;i<14;i++){a=i*Math.PI/7;var q=i%2?46:33;g+='M'+(Math.cos(a)*q*.35).toFixed(1)+' '+(Math.sin(a)*q*.35).toFixed(1)+'L'+(Math.cos(a)*q).toFixed(1)+' '+(Math.sin(a)*q).toFixed(1);}
 return '<svg class="fx-bu" style="left:'+x+'%;top:'+y+'%;width:'+w+'px;height:'+w+'px;margin:-'+w/2+'px;animation-delay:'+d+'s" viewBox="-50 -50 100 100" aria-hidden="true"><path d="'+g+'" stroke="'+col+'" stroke-width="3" stroke-linecap="round" fill="none"/><circle r="3" fill="'+col+'"/></svg>';}
function city(){ /* soft skyline with fireworks: 800 x 220 */
 var g='',i,h=[52,78,60,96,70,118,64,88,134,74,102,58,92,66,112,80,56,98,70,60];
 h.forEach(function(v,i){g+='<path d="M'+i*40+' 220v-'+(v+14)+'h36v'+(v+14)+'z" fill="#e3d8d6"/>';});
 h.slice().reverse().forEach(function(v,i){v*=.62;g+='<path d="M'+(i*40+16)+' 220v-'+v+'h32v'+v+'z" fill="#c9b5b3"/>';for(var j=0;j<3;j++)g+='<path class="'+((i+j)%3?'':'fx-tw')+'" style="animation-delay:-'+((i*.4+j)%2.8).toFixed(1)+'s" d="M'+(i*40+23+(j%2)*10)+' '+(212-v+9+j*9).toFixed(0)+'h5v5h-5z" fill="#fbf3ee"/>';});
 return g;
}
function scene(cls,n){var o='',i;for(i=0;i<(n||1);i++)o+='<svg viewBox="0 0 800 220" aria-hidden="true">'+(S==='xmas'?village():city())+'</svg>';return '<div class="fx-deco fx-scene '+(cls||'')+'">'+o+'</div>';}
function sky(cls,dark){var a=dark?'#f4ece4':'#9b3a3f',b=dark?'#d3a5a2':'#c48b88',c=dark?'#b5c7bd':'#7f988b';return '<div class="fx-deco fx-sky '+cls+'" aria-hidden="true">'+burst(12,34,84,a,-.2)+burst(88,30,92,b,-2)+burst(26,72,58,c,-1.3)+burst(77,74,62,a,-.9)+(dark?burst(52,40,110,a,-1.6):'')+'</div>';}

/* pine garland (or bunting lights) that hangs along the top edge of a banner, repeated across its width */
function garland(){
 var x=S==='xmas',n=Math.ceil((innerWidth||1440)/240)+1,h='',i,t,g='',y;
 for(t=0;t<=1.0001;t+=1/30){y=3+60*t*(1-t);var px=t*240;if(x){g+='M'+px.toFixed(1)+' '+y.toFixed(1)+'l-5 -6M'+px.toFixed(1)+' '+y.toFixed(1)+'l5 7M'+px.toFixed(1)+' '+y.toFixed(1)+'l-6 5M'+px.toFixed(1)+' '+y.toFixed(1)+'l6 -5';}}
 var wire='<path d="M0 3Q120 33 240 3" fill="none" stroke="'+(x?'#3d5a4c':'#8d7f80')+'" stroke-width="'+(x?3:1.4)+'"/>'+(x?'<path d="'+g+'" stroke="#4d6e5e" stroke-width="2" stroke-linecap="round" fill="none"/>':'');
 var items='',hang='';
 if(x){
  [[40,13,8],[120,18,10],[200,13,8]].forEach(function(p,i){var R=p[2];hang+='<svg class="fx-sw" style="left:'+(p[0]-12)+'px;top:'+(p[1]-1)+'px;animation-delay:-'+i*.8+'s" width="24" height="34" viewBox="-12 0 24 34"><path d="M0 0v8" stroke="#8d7f80"/><circle cy="'+(7+R)+'" r="'+R+'" fill="'+['#9b3a3f','#f4ece4','#b97b78'][i]+'" stroke="rgba(60,40,40,.18)"/><path d="M'+(-R*.45)+' '+(4+R)+'q2-4 5-4" stroke="#fff" stroke-width="1.8" fill="none" opacity=".75" stroke-linecap="round"/></svg>';});
  [16,64,92,148,176,224].forEach(function(q,i){t=q/240;items+='<circle class="fx-tw" style="animation-delay:-'+(i*.6%2.8).toFixed(1)+'s" cx="'+q+'" cy="'+(5+60*t*(1-t)).toFixed(1)+'" r="3.2" fill="'+(i%2?'#fff6ee':'#e0b3ae')+'"/>';});
 }else [20,60,100,140,180,220].forEach(function(q,i){t=q/240;y=3+60*t*(1-t);items+='<path d="M'+(q-8)+' '+y.toFixed(1)+'h16l-8 17z" fill="'+['#9b3a3f','#efe3dc','#8fa79a'][i%3]+'" stroke="rgba(60,40,40,.12)"/>';});
 for(i=0;i<n;i++)h+='<span><svg viewBox="0 0 240 52" width="240" height="52">'+wire+items+'</svg>'+hang+'</span>';
 return '<div class="fx-deco fx-garland" aria-hidden="true">'+h+'</div>';
}
function deer(x){return '<g transform="translate('+x+' 0)"><path d="M4 24q8-6 20-3l7-9 5 1 3 4-6 2-4 9q-9 5-23 2z"/><path d="M8 27l-6 11M12 29l-2 10M25 28l7 8M22 29l3 10" fill="none" stroke-width="2.1"/><path d="M33 12l-3-9M31.500 7l-5-3M35 12l3-8M37 7l4-2" fill="none" stroke-width="1.500"/></g>';}
function sleigh(){return '<div class="fx-deco fx-sleigh" aria-hidden="true"><svg viewBox="0 0 190 56" fill="currentColor" stroke="currentColor" stroke-linecap="round">'+deer(98)+deer(144)+'<path d="M50 27L102 22M50 29L148 22" fill="none" stroke-width="1"/><path d="M6 14q2 18 14 20h24q10-2 10-14-7 6-18 4-16-2-18-12-6-4-12 2z" fill="#9b3a3f" stroke="#9b3a3f"/><path d="M8 42h44q8-1 8-8M18 35v7M42 35v7" fill="none" stroke-width="2"/><circle cx="20" cy="11" r="10" fill="#4d6e5e" stroke="none"/><circle cx="37" cy="17" r="7.500" fill="#f4ece4" stroke="none"/><circle cx="37" cy="8" r="4.500" fill="#f0d9cd" stroke="none"/><path d="M32 6q2-8 9-6l4 4-5 2z" fill="#9b3a3f" stroke="none"/></svg></div>';}

/* app opening animation: the wish under the logo, inside a full illustrated scene */
F.splash=function(){
 var s=D.getElementById('splash');if(!s)return;var x=S==='xmas',g='',i,a,r,b='',c=['#9b3a3f','#3d5a4c','#c9a3a0','#8d9a93'];
 if(x){
  for(i=0;i<=36;i++){a=(-10+i*200/36)*Math.PI/180;r=79;var px=110+r*Math.cos(a),py=110+r*Math.sin(a),dir=i<18?1:-1;
   [-.75,.75].forEach(function(o){var t=a-dir*Math.PI/2+o;g+='M'+px.toFixed(1)+' '+py.toFixed(1)+'l'+(11*Math.cos(t)).toFixed(1)+' '+(11*Math.sin(t)).toFixed(1);});}
  g='<path d="'+g+'" fill="none" stroke="#3d5a4c" stroke-width="1.9" stroke-linecap="round"/><g fill="#9b3a3f"><circle cx="103" cy="188" r="5"/><circle cx="117" cy="188" r="5"/><circle cx="110" cy="198" r="5"/></g>';
  [10,40,65,115,140,170].forEach(function(q,i){a=q*Math.PI/180;g+='<circle class="fx-tw" style="animation-delay:-'+i*.5+'s" cx="'+(110+79*Math.cos(a)).toFixed(1)+'" cy="'+(110+79*Math.sin(a)).toFixed(1)+'" r="3.4" fill="'+(i%2?'#fff':'#d3a5a2')+'" stroke="#9b3a3f" stroke-width=".7"/>';});
 }else for(i=0;i<9;i++){a=(i*40-90)*Math.PI/180;r=i%2?11:7;g+='<path class="fx-tw" style="animation-delay:-'+i*.3+'s" fill="'+c[i%2?0:2]+'" transform="translate('+(110+82*Math.cos(a)).toFixed(1)+' '+(110+82*Math.sin(a)).toFixed(1)+') scale('+r/11+')" d="M0-10l2.2 7.8L10 0 2.2 2.2 0 10-2.2 2.2-10 0l7.8-2.2z"/>';}
 s.querySelector('.sp-stage').insertBefore(el('<svg class="fx-wreath" viewBox="0 0 220 220">'+g+'</svg>'),s.querySelector('.sp-logo'));
 for(i=0;i<20;i++)b+='<i style="left:'+((i*61+7)%100)+'%;animation-delay:-'+(i*.53%6).toFixed(2)+'s;animation-duration:'+(5+i%4)+'s;'+(x?'width:'+(11+i%3*4)+'px;color:#a9b8c1':'width:6px;height:9px;background:'+c[i%4])+'">'+(x?FLAKE:'')+'</i>';
 [scene('in-splash'),x?'':sky('in-splash'),'<div class="fx-fall">'+b+'</div>',garland(),x?sleigh():''].reverse().forEach(function(h){if(h)s.insertBefore(el(h),s.firstChild);});
 s.querySelector('.sp-tag').outerHTML='<p class="fx-wish">'+(x?'Merry Christmas':'Happy New Year 2027')+'</p><p class="fx-sub">'+(x?'and Happy Holidays to your family':'Thank you for travelling with us since 1981')+'</p>';
};
/* illustrated greeting card inside the home page (under the search box) and the app home (under the top banner) */
function card(){
 var x=S==='xmas',b='',i;if(x)for(i=0;i<12;i++)b+='<i style="left:'+((i*37+5)%100)+'%;animation-delay:-'+(i*.9%7).toFixed(1)+'s;animation-duration:'+(7+i%4)+'s;width:'+(8+i%3*3)+'px;color:#a9b8c1">'+FLAKE+'</i>';
 return el('<div class="fx-deco fx-card" role="note">'+scene('',3)+(x?'':sky('in-card'))+(x?'<div class="fx-fall">'+b+'</div>':'')+garland()+'<div class="fx-card-t"><b>'+(x?'Merry Christmas':'Happy New Year 2027')+'</b><span>'+(x?'Wishing your family a joyful holiday season':'May this year take you somewhere wonderful')+'</span></div></div>');
}

/* light canvas animation: snow (continuous) or one burst of paper confetti. Stops off-screen, in hidden tabs and on slow phones. */
var still=matchMedia('(prefers-reduced-motion:reduce)').matches,slow=(navigator.deviceMemory&&navigator.deviceMemory<=2)||(navigator.hardwareConcurrency&&navigator.hardwareConcurrency<=2&&innerWidth<900)||(navigator.connection&&navigator.connection.saveData);
var cv,run=false,seen=true,raf=0;
function animate(box,kind){
 cv=D.createElement('canvas');cv.className='fx-canvas';cv.setAttribute('aria-hidden','true');box.appendChild(cv);
 var c=cv.getContext('2d'),W,h,P=[],small=innerWidth<900,last=0,t0=0,bad=0,fr=0,COL=['#9b3a3f','#3d5a4c','#c9a3a0','#8d9a93','#efe6df'];
 function size(){W=box.clientWidth;h=box.clientHeight;var r=Math.min(devicePixelRatio||1,1.5);cv.width=W*r;cv.height=h*r;c.setTransform(r,0,0,r,0,0);}
 size();addEventListener('resize',size);
 var n=kind==='snow'?(small?14:30):(small?36:70),i;
 for(i=0;i<n;i++)P.push(kind==='snow'?{x:Math.random(),y:Math.random()*h,r:1+Math.random()*1.9,v:14+Math.random()*16,p:Math.random()*6.3,o:.35+Math.random()*.35}
  :{x:Math.random(),y:-10-Math.random()*h*.7,r:3+Math.random()*3,v:70+Math.random()*60,p:Math.random()*6.3,k:COL[i%COL.length],o:.8});
 function stop(){run=false;cancelAnimationFrame(raf);}
 function frame(t){
  if(!run)return;var dt=last?(t-last)/1000:0;last=t;
  if(dt>.045&&fr>5)bad++;if(++fr===90){if(bad>30&&small){stop();cv.remove();cv=null;return;}}
  dt=Math.min(dt,.05);t0+=dt;c.clearRect(0,0,W,h);var live=0;
  P.forEach(function(f){f.y+=f.v*dt;f.p+=dt*(kind==='snow'?.6:3);var x=f.x*W+Math.sin(f.p)*(kind==='snow'?12:9);
   if(kind==='snow'){if(f.y>h+5){f.y=-5;f.x=Math.random();}c.globalAlpha=f.o;c.fillStyle='#fff';c.shadowColor='rgba(70,80,95,.5)';c.shadowBlur=2;c.beginPath();c.arc(x,f.y,f.r,0,6.3);c.fill();}
   else if(f.y<h+10){live++;c.save();c.globalAlpha=f.o*Math.max(0,Math.min(1,(h-f.y)/90));c.translate(x,f.y);c.rotate(f.p);c.scale(1,Math.cos(f.p*1.7));c.fillStyle=f.k;c.fillRect(-f.r,-f.r*.6,f.r*2,f.r*1.2);c.restore();}});
  if(kind!=='snow'&&!live){stop();cv.remove();cv=null;return;}
  raf=requestAnimationFrame(frame);
 }
 function sync(){if(!cv)return;var go=seen&&!D.hidden;if(go&&!run){run=true;last=0;raf=requestAnimationFrame(frame);}else if(!go)stop();}
 if(window.IntersectionObserver)new IntersectionObserver(function(e){seen=e[e.length-1].isIntersecting;sync();}).observe(box);
 D.addEventListener('visibilitychange',sync);sync();
}
function start(){
 var app=H.classList.contains('is-app'),home=app?D.querySelector('.ah-ph'):D.querySelector('.home-hero');
 if(slow||still)H.classList.add('fx-still');
 (app&&location.pathname==='/'?[home]:D.querySelectorAll('main section.hero,body>section.hero')).forEach(function(x){if(x&&x.offsetHeight)x.appendChild(el(garland()));});
 if(home&&location.pathname==='/'){
  if(S==='xmas')home.appendChild(el(sleigh()));
  if(!app)home.appendChild(el(S==='xmas'?scene('in-hero',5):sky('in-hero',1)));
  var at=app?D.getElementById('ahHero'):D.querySelector('.home-hero+.fsec')||D.querySelector('.fsec');
  if(at){var k=card();if(!app){var w=el('<div class="fx-deco wrap fx-cardwrap"></div>');w.appendChild(k);k=w;}at.parentNode.insertBefore(k,at.nextSibling);}
 }
 if(window.IntersectionObserver){var io=new IntersectionObserver(function(e){e.forEach(function(v){v.target.classList.toggle('fx-off',!v.isIntersecting);});});D.querySelectorAll('.fx-garland,.fx-scene,.fx-sky,.fx-fall').forEach(function(x){io.observe(x);});}
 /* if this device cannot keep up, freeze the decorations: they stay visible, the page stays quick */
 if(!still&&!slow)setTimeout(function(){if(D.hidden)return;var n=0,t0=performance.now();(function f(){n++;var d=performance.now()-t0;if(D.hidden)return;if(d<2000)requestAnimationFrame(f);else if(n/d*1000<22){H.classList.add('fx-still');if(cv){run=false;cv.remove();cv=null;}}})();},4000);
 if(!home||location.pathname!=='/'||still||slow)return;
 if(S==='newyear'){try{if(!q&&localStorage.getItem('rtt_ny27'))return;localStorage.setItem('rtt_ny27','1');}catch(e){}}
 setTimeout(function(){animate(home,S==='xmas'?'snow':'confetti');},D.getElementById('splash')?2600:400);
}
if(D.readyState==='complete')start();else addEventListener('load',start);

/* page left open across a change-over: drop the old theme at once; new slides come with the next page load */
function check(){var n=stage();if(n===S)return;var s=D.getElementById('fxStrip');
 if(cv){run=false;cv.remove();cv=null;}D.querySelectorAll('.fx-deco').forEach(function(x){x.remove();});
 H.classList.remove('fx-xmas','fx-ny');
 if(n){H.classList.add('fx-ny');if(s)s.querySelector('span').textContent=TEXT[n];}else{H.classList.remove('fx');if(s)s.remove();}S=F.stage=n;}
setInterval(check,30000);D.addEventListener('visibilitychange',check);
})();
