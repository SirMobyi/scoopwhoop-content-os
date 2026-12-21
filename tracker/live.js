// Live features: saved state (db) and search (sample). Both are optional; without them the page still reads and copies.
// Everything from the database or from Claude's answer is placed as text, and links must be https.
const use=n=>window.claude?.use?window.claude.use(n).catch(()=>null):Promise.resolve(null);
const H=(t,a={},...k)=>{const e=document.createElement(t);for(const[x,v]of Object.entries(a)){if(x==='text')e.textContent=v;else if(x.startsWith('on'))e.addEventListener(x.slice(2),v);else if(v!==false&&v!=null)e.setAttribute(x,v===true?'':v)}e.append(...k.filter(Boolean));return e};
const https=u=>typeof u==='string'&&/^https:\/\//.test(u), uid=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,7);
const fmtName=id=>{const f=all.find(x=>x.id===id);return f?f.n.replace(/&[a-z]+;|[“”]/g,''):''};
const say=(id,msg)=>{const e=$(id);if(!e)return;e.textContent=msg;clearTimeout(e._t);e._t=setTimeout(()=>e.textContent='',7000)};
let db=null, sample=null, hidden=new Map(), decisions=new Map(), gen=[], rows=new Map();

/* ---- band and counts ---- */
function counts(){
 const vis=ideas.filter(d=>!hidden.has('idea_'+d.id)), wait=vis.filter(d=>(decisions.get('idea_'+d.id)||d.status)==='proposed').length+gen.length;
 const pcs=DATA.pieces.filter(p=>!hidden.has(pkey(p))), doubt=pcs.filter(p=>p.doubts.length).length, open=[...rows.values()].filter(r=>r.stage!=='Posted').length;
 $('n-ideas').textContent=wait||''; $('n-pieces').textContent=pcs.length||''; $('n-tracker').textContent=rows.size||'';
 const cell=(href,n,label)=>H('a',{href},H('b',{text:String(n)}),H('span',{text:label}));
 $('band').replaceChildren(cell('#ideas',wait,(wait===1?'idea waits':'ideas wait')+' for your call'),cell('#pieces',pcs.length,'in progress, '+doubt+' with open doubts'),cell('#tracker',db?open:'–',db?'on the tracker, not yet posted':'tracker needs sign-in'));
 $('restore').hidden=!hidden.size; $('restore-n').textContent=hidden.size+' deleted from this page.';
}
function applyState(){
 document.querySelectorAll('[data-key]').forEach(c=>{c.hidden=hidden.has(c.dataset.key);
  const st=decisions.get(c.dataset.key), chip=c.querySelector('.st'); if(st&&chip){chip.textContent=st;chip.className='st '+st;c.classList.toggle('need',st==='proposed');const b=c.querySelector('.calls');if(b)b.hidden=st!=='proposed'}});
 counts();
}

/* ---- delete, approve, reject (file ideas and drafts) ---- */
document.addEventListener('click',async e=>{
 const d=e.target.closest('[data-del]'); if(d){
  if(!d._armed){d._armed=1;const was=d.textContent;d.textContent='Delete for good?';setTimeout(()=>{d._armed=0;d.textContent=was},4000);return}
  const key=d.dataset.del, label=d.dataset.label;
  if(db){try{await db.doc('hidden/'+key).set({key,label,at:Date.now()})}catch(err){say('said-live','Could not save the delete. Try again.')}}
  else copy(`Delete ${label} from the scoopwhoop-content-os folder.`,'said-live');
  return}
 const c=e.target.closest('[data-call]'); if(c){const d=ideas[c.dataset.idea], st=c.dataset.call, key='idea_'+d.id;
  if(db){try{await db.doc('decisions/'+key).set({key,id:d.id,status:st,at:Date.now()});say('said-i'+c.dataset.idea,st==='approved'?'Saved. Claude starts the draft on its next run.':'Saved.')}catch(err){say('said-i'+c.dataset.idea,'Could not save. Try again.')}}
  else copy(st==='approved'?`Approve idea ${d.id} and write the draft with the scoopwhoop-content-os skill. Show me the draft before rendering.`:`Reject idea ${d.id} in the scoopwhoop-content-os ideas folder.`,'said-i'+c.dataset.idea)}
});
$('restore-all').onclick=async()=>{if(!db)return;for(const k of [...hidden.keys()]){try{await db.doc('hidden/'+k).delete()}catch(e){}}};

/* ---- generated ideas ---- */
function useIdea(g){const r=$('fmt-'+g.format)||$('fmt-any');r.checked=true;$('d-angle').value=g.line+(g.links.length?'\nSources: '+g.links.map(l=>l.url).join(' , '):'');brief();location.hash='start';$('d-material').focus()}
function drawGen(){
 $('gen-list').replaceChildren(...gen.map(g=>H('li',{class:'gline'},
  H('div',{class:'gtext'},H('span',{text:g.line}),g.format&&fmtName(g.format)?H('span',{class:'chip',text:fmtName(g.format)}):null,
   ...g.links.filter(l=>https(l.url)).map(l=>H('a',{href:l.url,rel:'noopener',text:l.title||new URL(l.url).hostname}))),
  H('div',{class:'btnrow'},H('button',{class:'btn sm',text:'Make this',onclick:()=>useIdea(g)}),
   H('button',{class:'btn alt sm',text:'To tracker',onclick:()=>addRow({title:g.line,format:g.format||'',stage:'Idea',link:(g.links[0]||{}).url||''})}),
   H('button',{class:'btn alt sm',text:'Delete',onclick:async()=>{if(db){try{await db.doc('gen_ideas/'+g.id).delete()}catch(e){}}else{gen=gen.filter(x=>x!==g);drawGen();counts()}}})))));
 $('gen-note').hidden=!gen.length;
}
$('gen-go').onclick=async()=>{
 const t=$('g-topic').value.trim(), btn=$('gen-go');
 if(!sample||!(await sample.limits().catch(()=>({}))).webSearch){copy($('rbrief').value.replace('what is worth posting today',t?'this topic: '+t:'what is worth posting today'),'said-gen');say('said-gen','Search is not available in this view. A research request was copied; paste it into Claude.');return}
 btn.disabled=true; say('said-gen','Searching. This takes a minute.');
 const fm=all.map(f=>`${f.id} = ${fmtName(f.id)}`).join('; ');
 const prompt=`You research story ideas for ScoopWhoop, an Indian youth media brand on Instagram. Today is ${new Date().toDateString()}. Search the web and find 5 story ideas ${t?'about: '+t:'worth posting today for a young Indian audience (entertainment, internet culture, sport, music)'}. Use only what you find in search results from the last few days. Reply with JSON only: an array of objects with "line" (one plain sentence, under 22 words, saying what happened), "format" (the one id that fits, from: ${fm}) and "links" (one to three objects with "title", the outlet's name, and "url", the https address of the page you relied on). Do not invent facts, names, numbers or quotes. Leave an idea out if you have no source for it.`;
 try{
  const out=await sample.json(prompt,{webSearch:true,modelTier:'default',cache:false});
  const list=(Array.isArray(out)?out:[]).filter(o=>o&&typeof o.line==='string').slice(0,8).map(o=>({id:uid(),line:o.line.slice(0,300),format:all.some(f=>f.id===o.format)?o.format:'',links:(Array.isArray(o.links)?o.links:[]).filter(l=>l&&https(l.url)).slice(0,3).map(l=>({title:String(l.title||'').slice(0,80),url:l.url})),at:Date.now()}));
  if(!list.length){say('said-gen','Nothing usable came back. Try a narrower topic.')}
  else if(db){for(const g of list)await db.doc('gen_ideas/'+g.id).set(g);say('said-gen',list.length+' ideas added.')}
  else{gen=[...list,...gen];drawGen();counts();say('said-gen',list.length+' ideas added. They are not saved in this view.')}
 }catch(err){say('said-gen',err&&err.code==='rate_limited'?'Too many requests just now. Wait a minute and try again.':'The search did not finish. Try again.')}
 btn.disabled=false;
};

/* ---- tracker sheet ---- */
const STAGES=['Idea','Approved','Draft','In edit','Review','Scheduled','Posted'], COLS=[['title','Piece'],['format','Format'],['stage','Stage'],['owner','Owner'],['due','Due'],['link','Link'],['notes','Notes']];
const save=(id,k,v)=>db&&db.doc('tracker/'+id).update({[k]:v}).catch(()=>say('said-sheet','Could not save that change.'));
function field(r,k){
 let e;
 if(k==='format'){e=H('select',{},H('option',{value:'',text:'—'}),...all.map(f=>H('option',{value:f.id,text:fmtName(f.id)})))}
 else if(k==='stage'){e=H('select',{},...STAGES.map(s=>H('option',{value:s,text:s})))}
 else e=H('input',{type:k==='due'?'date':'text'});
 e.id='t-'+r.id+'-'+k; e.dataset.k=k; e.setAttribute('aria-label',COLS.find(c=>c[0]===k)[1]); e.value=r[k]||(k==='stage'?'Idea':'');
 e.addEventListener('change',()=>save(r.id,k,e.value)); return e;
}
function drawRows(){
 const body=$('sheet-body'), have=new Map([...body.children].map(tr=>[tr.dataset.id,tr]));
 const sorted=[...rows.values()].sort((a,b)=>(a.at||0)-(b.at||0));
 for(const r of sorted){let tr=have.get(r.id);
  if(!tr){tr=H('tr',{'data-id':r.id},...COLS.map(([k])=>H('td',{class:'c-'+k},field(r,k))),H('td',{},H('button',{class:'btn alt sm','data-row':r.id,text:'Delete'})));body.append(tr)}
  else for(const e of tr.querySelectorAll('[data-k]')){const v=r[e.dataset.k]||(e.dataset.k==='stage'?'Idea':'');if(e!==document.activeElement&&e.value!==v)e.value=v}
  tr.dataset.stage=r.stage||'Idea'; have.delete(r.id)}
 for(const tr of have.values())tr.remove();
 $('sheet-empty').hidden=!!rows.size||!db; counts();
}
async function addRow(seed={}){if(!db){say('said-live','The tracker needs you signed in on claude.ai.');return}
 const r={id:uid(),title:'',format:'',stage:'Idea',owner:'',due:'',link:'',notes:'',at:Date.now(),...seed};
 try{await db.doc('tracker/'+r.id).set(r);say('said-live','Added to the tracker.')}catch(e){say('said-sheet','Could not add the row.')}}
window.addRow=addRow;
$('sheet-add').onclick=()=>addRow().then(()=>setTimeout(()=>{const l=$('sheet-body').lastElementChild;l&&l.querySelector('input').focus()},400));
$('sheet-body').addEventListener('click',async e=>{const b=e.target.closest('[data-row]');if(!b)return;
 if(!b._armed){b._armed=1;b.textContent='Sure?';setTimeout(()=>{b._armed=0;b.textContent='Delete'},4000);return}
 try{await db.doc('tracker/'+b.dataset.row).delete()}catch(err){say('said-sheet','Could not delete the row.')}});
const sheetRows=()=>[...rows.values()].sort((a,b)=>(a.at||0)-(b.at||0)).map(r=>Object.fromEntries(COLS.map(([k,l])=>[l,k==='format'?fmtName(r[k])||'':r[k]||''])));
$('sheet-copy').onclick=()=>copy([COLS.map(c=>c[1]).join('\t'),...sheetRows().map(r=>Object.values(r).map(v=>String(v).replace(/[\t\n]/g,' ')).join('\t'))].join('\n'),'said-sheet');
addEventListener('claude:export',e=>e.detail.setRows('#sheet',sheetRows()));
document.addEventListener('click',e=>{const b=e.target.closest('[data-track]');if(b)addRow({title:b.dataset.track,format:b.dataset.fmt||'',stage:b.dataset.stage||'Idea'})});

/* ---- connect ---- */
counts();
const slow=setTimeout(()=>{if(!db)$('live-note').hidden=false},10000);
use('sample').then(s=>{sample=s});
use('db').then(d=>{ db=d; clearTimeout(slow); $('live-note').hidden=!!d; if(!d){counts();return}
 const sub=(col,fn)=>{try{db.collection(col).onSnapshot(s=>fn(s.docs.map(x=>x.data())),()=>{})}catch(e){}};
 sub('hidden',a=>{hidden=new Map(a.map(x=>[x.key,x]));applyState()});
 sub('decisions',a=>{decisions=new Map(a.map(x=>[x.key,x.status]));applyState()});
 sub('gen_ideas',a=>{gen=a.sort((x,y)=>(y.at||0)-(x.at||0));drawGen();counts()});
 sub('tracker',a=>{rows=new Map(a.map(x=>[x.id,x]));drawRows()});
 counts();
});
