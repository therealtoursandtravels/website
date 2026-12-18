// Lists every sentence Jaya (website voice assistant) can say, with its clip id.
// Usage: node tools/jaya/clips.js js/voice.js > clips.json
const fs=require('fs');const src=fs.readFileSync(process.argv[2],'utf8');
const cut=(a,b)=>{const i=src.indexOf(a),j=src.indexOf(b,i);if(i<0||j<0)throw new Error('marker '+a);return src.slice(i,j);};
const code=[
 "var PHONE='98431 21212',EMAIL='enquiry@therealtoursandtravels.com';",
 cut("var L=function","var CHIPS"),
 cut("function spoken(","/*CLIPS*/"), cut("/*CLIPS*/","/*/CLIPS*/"),
 cut("var DESTS=","/* ---------- lead capture"),
 "module.exports={KB,DESTS,destAnswer,plan,ck,PHONE};"].join('\n');
const m={exports:{}};new Function('module',code)(m);const {KB,DESTS,destAnswer,plan,ck,PHONE}=m.exports;
const SUF='\n\nWould you like our team to call you? Just say yes.';
const texts=[];
['Good morning','Good afternoon','Good evening'].forEach(g=>texts.push('Namaste, '+g.toLowerCase()+'! I am Jaya, your travel assistant at The Real Tours and Travels. Tap the mic and tell me about your travel plans, or choose an option below.'));
KB.forEach(it=>{texts.push(it.a);texts.push(it.a+SUF);});
DESTS.forEach(x=>['visa','best time',''].forEach(q=>{const r=destAnswer(x,q);texts.push(r.a);texts.push(r.a+SUF);}));
// literal replies written in the code
const re=/bot\('((?:[^'\\]|\\.)*)'\s*[,)]/g;let k;while((k=re.exec(src)))texts.push(k[1].replace(/\\'/g,"'"));
texts.push('No problem. Ask me anything else, or call us on '+PHONE+'.');
texts.push('Thank you, Rahul ji. Please tell me your 10-digit mobile number.');
texts.push('Thank you, Rahul ji! Your request is received (reference VA-AB12CD). Our team will call you shortly.');
for(let n=1;n<10;n++)texts.push('I got '+'9876543210'.slice(0,10-n).split('').join(' ')+'. Please say the remaining '+n+' digits.');
texts.push('Your number is 98765 43210. Is that correct?');texts.push('Your number is +9715012345.');
const out={};texts.forEach(t=>plan(t).forEach(s=>{out[ck(s)]=s;}));
['zero','one','two','three','four','five','six','seven','eight','nine','plus'].forEach(s=>out[ck(s)]=s);
const seen={};for(const [h,s] of Object.entries(out)){if(seen[h]&&seen[h]!==s)throw new Error('hash clash');seen[h]=s;}
process.stdout.write(JSON.stringify(out,null,0));
