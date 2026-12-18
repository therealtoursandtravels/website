// Jaya (website voice assistant) – lists what she can say.
//   node tools/jaya/clips.js js/voice.js strings            -> every English text that needs a translation
//   node tools/jaya/clips.js js/voice.js clips <en|hi|mr|gu> -> {clipId: sentence} for that language
const fs=require('fs');const [,,file,mode,lang='en']=process.argv;const src=fs.readFileSync(file,'utf8');
const cut=(a,b)=>{const i=src.indexOf(a),j=src.indexOf(b,i);if(i<0||j<0)throw new Error('marker '+a);return src.slice(i,j);};
const used=new Set();
const code=[
 "var PHONE='98431 21212',EMAIL='enquiry@therealtoursandtravels.com',LG=G.LG,TR=G.TR;",
 "function T(s,v){G.used.add(s);var t=(LG!=='en'&&TR[LG]&&TR[LG][s])||s;if(LG!=='en'&&!(TR[LG]&&TR[LG][s]))G.miss.add(s);if(v)t=t.replace(/\\{(\\w+)\\}/g,function(_,k){return v[k]!=null?v[k]:'';});return t;}",
 cut("var L=function","var CHIPS"), cut("var CHIPS","\n"),
 cut("function spoken(","/*CLIPS*/"), cut("/*CLIPS*/","/*/CLIPS*/"),
 cut("var DESTS=","/* ---------- lead capture"),
 "return {KB,DESTS,destAnswer,plan,ck,digs,CHIPS};"].join('\n');
const tr=lang==='en'?{}:{[lang]:JSON.parse(fs.readFileSync(require('path').join(require('path').dirname(file),'jaya-i18n.json'),'utf8')).t[lang]};
const G={LG:mode==='strings'?'en':lang,TR:tr,used,miss:new Set()};
const {KB,DESTS,destAnswer,plan,ck,digs,CHIPS}=new Function('G',code)(G);
const T=(s,v)=>{used.add(s);let t=(G.LG!=='en'&&tr[G.LG]&&tr[G.LG][s])||s;if(G.LG!=='en'&&!(tr[G.LG]&&tr[G.LG][s]))G.miss.add(s);if(v)t=t.replace(/\{(\w+)\}/g,(_,k)=>v[k]!=null?v[k]:'');return t;};
const SUF=()=>'\n\n'+T('Would you like our team to call you? Just say yes.');
const utter=[]; // [text, pieces?]
['Good morning','Good afternoon','Good evening'].forEach(g=>utter.push([T('Namaste, '+g.toLowerCase()+'!')+' '+T('I am Jaya, your travel assistant at The Real Tours and Travels. Tap the mic and tell me about your travel plans, or choose an option below.')]));
KB.forEach(it=>{utter.push([T(it.a)]);utter.push([T(it.a)+SUF()]);(it.l||[]).forEach(l=>T(l.t));});
DESTS.forEach(x=>['visa','best time',''].forEach(q=>{const r=destAnswer(x,q);utter.push([r.a]);utter.push([r.a+SUF()]);r.l.forEach(l=>T(l.t));}));
// literal T('...') texts in the code
const re=/T\('((?:[^'\\]|\\.)*)'\s*[,)]/g;let k;const lits=[];while((k=re.exec(src)))lits.push(k[1].replace(/\\'/g,"'"));
const UI=new Set(['Type or tap the mic…','Travel assistant · Online 24/7','Speaking…','Listening… say your number slowly','Listening… speak now','Tap the mic when you are ready to speak.','Microphone is blocked – please allow it in your browser, or type.',"I didn't hear anything.",'Voice needs internet – please type, or try again.','No microphone found – please type.',"Voice input isn't supported in this browser – please type.",'Also send on WhatsApp','Please continue.']);
const tmpl=/\{\w+\}/;
lits.forEach(s=>{if(!tmpl.test(s)&&!UI.has(s))utter.push([T(s)]);else T(s);});
CHIPS.forEach(c=>T(c));['Domestic holidays','International holidays'].forEach(c=>T(c));
['May I know your good name?','Please tell me your 10-digit mobile number.','Is your number correct?','Where would you like to go, or which service do you need?','How many people are travelling?','Please continue.'].forEach(s=>utter.push([T(s)]));
utter.push([T('No problem. Ask me anything else, or call us on {p}.',{p:'98431 21212'})]);
utter.push(['',[T('Thank you ji. Please tell me your 10-digit mobile number.')]]);
utter.push(['',[T('Thank you ji! Your request is received. Our team will call you shortly.')]]);
for(let n=1;n<10;n++)utter.push(['',[T('I got'),T('Please say the remaining {n} digits.',{n})]]);
utter.push(['',[T('Your number is'),T('Is that correct?')]]);
['Thank you, {name} ji. Please tell me your 10-digit mobile number.','I got {d}. Please say the remaining {n} digits.','Your number is {d}. Is that correct?','Thank you, {name} ji! Your request is received (reference {ref}). Our team will call you shortly.'].forEach(s=>T(s));
if(mode==='strings'){process.stdout.write(JSON.stringify([...used],null,1));process.exit(0);}
const out={};utter.forEach(([t,sp])=>plan(t,sp).forEach(s=>{out[ck(s)]=s;}));
digs('0123456789+').forEach(s=>out[ck(s)]=s);
const seen={};for(const [h,s] of Object.entries(out)){if(seen[h]&&seen[h]!==s)throw new Error('hash clash');seen[h]=s;}
if(G.miss.size)process.stderr.write('MISSING '+lang+': '+[...G.miss].slice(0,20).map(JSON.stringify).join('\n')+'\n('+G.miss.size+')\n');
process.stdout.write(JSON.stringify(out));
