const $=id=>document.getElementById(id);
let data=[],watch=new Set();try{watch=new Set(JSON.parse(localStorage.getItem('research-watchlist')||'[]'));}catch{}
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const safeURL=s=>{try{const u=new URL(s);return ['https:','http:'].includes(u.protocol)?u.href:'';}catch{return '';}};
const upcoming=r=>r.deadlines.filter(d=>Date.parse(d.utc)>Date.now()).sort((a,b)=>Date.parse(a.utc)-Date.parse(b.utc));
function nextCycles(rows,verifiedOnly,now=Date.now()){
 const allowed=rows.filter(r=>!verifiedOnly||r.status==="verified"||(r.status==="unknown"&&!r.deadlines.length));
 const active=r=>r.deadlines.some(d=>Date.parse(d.utc)>now&&!/camera[- ]?ready|notification|decision|acceptance/i.test(d.kind))||(!r.deadlines.length&&Number(r.year)>=new Date(now).getUTCFullYear());
 const out=[...allowed];
 for(const name of new Set(rows.map(r=>r.name))){
  if(allowed.some(r=>r.name===name&&active(r)))continue;
  const history=rows.filter(r=>r.name===name).sort((a,b)=>Number(b.year)-Number(a.year));
  const last=history[0];
  out.push({...last,id:"next-cycle-"+name,label:name,year:"Next cycle",status:"unknown",deadlines:[],verified_on:null,source:name==="ASPLOS"?"https://www.asplos-conference.org/":(history.find(r=>r.source)||{}).source||"",note:"No upcoming "+(verifiedOnly?"verified ":"")+"submission deadline recorded. Next edition and dates are not confirmed. Enable past editions to see recorded history."});
 }
 return out;
}
function render(){
 const tz=$('timezone').value==='local'?Intl.DateTimeFormat().resolvedOptions().timeZone:$('timezone').value;
 const fmt=new Intl.DateTimeFormat('en-US',{timeZone:tz,month:'short',day:'numeric',year:'numeric',hour:'numeric',minute:'2-digit',timeZoneName:'short'});
 let rows=nextCycles(data,$("verified").checked).filter(r=>(!$('category').value||r.category===$('category').value)&&($('collection').value!=='watched'||watch.has(r.name))&&($("past").checked||(!r.deadlines.length&&(r.year==="Next cycle"||Number(r.year)>=new Date().getUTCFullYear()))||upcoming(r).length)&&(`${r.name} ${r.category} ${r.label}`.toLowerCase().includes($('search').value.toLowerCase())));
 rows.sort((a,b)=>(a.status==='verified'?0:1)-(b.status==='verified'?0:1)||(Date.parse(upcoming(a)[0]?.utc)||Infinity)-(Date.parse(upcoming(b)[0]?.utc)||Infinity)||a.name.localeCompare(b.name));
 $('count').textContent=`${rows.length} editions`;$('watched').textContent=watch.size;$('upcoming').textContent=data.filter(r=>r.status==='verified').reduce((n,r)=>n+upcoming(r).length,0);
 $('cards').innerHTML=rows.map(r=>{const next=upcoming(r)[0],days=next?Math.ceil((Date.parse(next.utc)-Date.now())/86400000):null;return `<article class="card"><div class="card-top"><span class="tag">${esc(r.category)}</span><button class="star" data-name="${esc(r.name)}" aria-label="${watch.has(r.name)?'Remove':'Add'} ${esc(r.name)} ${watch.has(r.name)?'from':'to'} watchlist" aria-pressed="${watch.has(r.name)}">${watch.has(r.name)?'★':'☆'}</button></div><h2>${esc(r.label)} <span class="year">${r.year}</span></h2><div><span class="status ${r.status}">${({verified:'Officially verified',unknown:'Awaiting announcement',unverified:'Needs verification',estimated:'Estimated · not confirmed'})[r.status]}</span></div><div class="countdown">${days!==null?`${days} day${days===1?'':'s'} left`:r.deadlines.length?'Submissions closed':'Date to be announced'}</div>${r.deadlines.map(d=>`<div class="deadline"><strong>${esc(d.kind)}${Date.parse(d.utc)<Date.now()?' · passed':''}</strong>${esc(fmt.format(new Date(d.utc)))}<small>Official: ${esc(d.local)} ${esc(d.timezone)}</small></div>`).join('')}<p class="note">${esc(r.note)}</p><div class="source">${safeURL(r.source)?`<a href="${esc(safeURL(r.source))}" target="_blank" rel="noopener">Official conference source</a>`:''}<small>${r.verified_on?`Last checked ${r.verified_on}`:'Not yet checked against official CFP'}</small></div></article>`}).join('')||'<p>No matching conferences. Try another filter.</p>';
 document.querySelectorAll('.star').forEach(b=>b.onclick=()=>{watch.has(b.dataset.name)?watch.delete(b.dataset.name):watch.add(b.dataset.name);try{localStorage.setItem('research-watchlist',JSON.stringify([...watch]));}catch{}render();});
}
for(const id of ['search','category','collection','timezone','past','verified'])$(id).addEventListener('input',render);
const selectedFeed=()=>new URL($('calendar-feed').value,location.href).href;
function updateCalendarLink(){ $('subscribe').href=selectedFeed().replace(/^https?:/,'webcal:'); $('copy').textContent='Copy calendar URL'; }
$('calendar-feed').addEventListener('change',updateCalendarLink);updateCalendarLink();
$('copy').onclick=async()=>{const feed=selectedFeed();try{await navigator.clipboard.writeText(feed);$('copy').textContent='Calendar URL copied';}catch{prompt('Copy this subscription URL',feed);}};
$('download').onclick=async()=>{const response=await fetch('deadlines.ics');const all=await response.text();const ids=new Set(data.filter(r=>watch.has(r.name)).map(r=>r.id));const events=(all.match(/BEGIN:VEVENT[\s\S]*?END:VEVENT/g)||[]).filter(e=>[...ids].some(id=>e.includes(`UID:${id}-`)));const ics='BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Research Deadlines//EN\r\n'+events.join('\r\n')+'\r\nEND:VCALENDAR\r\n';const url=URL.createObjectURL(new Blob([ics],{type:'text/calendar'}));const a=document.createElement('a');a.href=url;a.download='my-research-deadlines.ics';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
fetch('data.json').then(r=>{if(!r.ok)throw Error('Data unavailable');return r.json()}).then(payload=>{data=payload.conferences;for(const group of [...new Set(data.map(r=>r.category))].sort()){const opt=document.createElement('option');opt.value=group;opt.textContent=group;$('category').append(opt);}$('updated').textContent=`Built ${new Date(payload.built_at).toLocaleDateString()}`;render();setInterval(render,60000);}).catch(()=>{$('cards').textContent='Unable to load deadlines. Please refresh or check the repository.';});
