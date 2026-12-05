const $=id=>document.getElementById(id);
let data=[],watch=new Set();try{watch=new Set(JSON.parse(localStorage.getItem('research-watchlist')||'[]'));}catch{}
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const safeURL=s=>{try{const u=new URL(s);return ['https:','http:'].includes(u.protocol)?u.href:'';}catch{return '';}};
const upcoming=r=>r.deadlines.filter(d=>Date.parse(d.utc)>Date.now()).sort((a,b)=>Date.parse(a.utc)-Date.parse(b.utc));
const opportunityType=r=>r.opportunity_type||(['QCCC','QEC workshops'].includes(r.name)?'workshop':'conference');
const typeLabel=r=>({conference:'Conference',workshop:'Workshop',poster:'Poster'})[opportunityType(r)];
const submissionUpcoming=r=>upcoming(r).filter(d=>!/camera[- ]?ready|notification|decision|acceptance|artifact|registration fee|rebuttal/i.test(d.kind));
// A date without a cutoff is not converted to a fabricated deadline. Keep it visible through its civil day worldwide.
const dateUpcoming=r=>!!r.announced_date&&Date.parse(r.announced_date+'T00:00:00Z')+36*3600000>Date.now();
const visibleOpportunity=r=>opportunityType(r)==='conference'||$('past').checked||submissionUpcoming(r).length||dateUpcoming(r)||(!r.announced_date&&!r.deadlines.length&&$('awaiting-cfp').checked);
const sortDeadline=r=>Date.parse(submissionUpcoming(r)[0]?.utc)||(dateUpcoming(r)?Date.parse(r.announced_date+'T00:00:00Z'):Infinity);
const submissionStatus=r=>r.opens_on&&new Date().toISOString().slice(0,10)<r.opens_on?'Scheduled to open '+r.opens_on:null;
function nextCycles(rows,verifiedOnly,now=Date.now()){
 const allowed=rows.filter(r=>!verifiedOnly||r.status==="verified"||(r.status==="unknown"&&!r.deadlines.length));
 const active=r=>r.deadlines.some(d=>Date.parse(d.utc)>now&&!/camera[- ]?ready|notification|decision|acceptance/i.test(d.kind))||(!r.deadlines.length&&Number(r.year)>=new Date(now).getUTCFullYear());
 const out=[...allowed];
 for(const name of new Set(rows.filter(r=>opportunityType(r)==='conference').map(r=>r.name))){
  if(allowed.some(r=>opportunityType(r)==='conference'&&r.name===name&&active(r)))continue;
  const history=rows.filter(r=>opportunityType(r)==='conference'&&r.name===name).sort((a,b)=>Number(b.year)-Number(a.year));
  const last=history[0];
  out.push({...last,id:"next-cycle-"+name,label:name,year:"Next cycle",status:"unknown",deadlines:[],verified_on:null,source:name==="ASPLOS"?"https://www.asplos-conference.org/":(history.find(r=>r.source)||{}).source||"",note:"No upcoming "+(verifiedOnly?"verified ":"")+"submission deadline recorded. Next edition and dates are not confirmed. Enable past editions to see recorded history."});
 }
 return out;
}
function render(){
 const tz=$('timezone').value==='local'?Intl.DateTimeFormat().resolvedOptions().timeZone:$('timezone').value;
 const fmt=new Intl.DateTimeFormat('en-US',{timeZone:tz,month:'short',day:'numeric',year:'numeric',hour:'numeric',minute:'2-digit',timeZoneName:'short'});
 let rows=nextCycles(data,$("verified").checked).filter(r=>(!$('category').value||r.category===$('category').value)&&($('collection').value!=='watched'||watch.has(r.name)||watch.has(r.parent))&&visibleOpportunity(r)&&(opportunityType(r)!=='conference'||$("past").checked||(!r.deadlines.length&&(r.year==="Next cycle"||Number(r.year)>=new Date().getUTCFullYear()))||upcoming(r).length)&&(!$("submission-type").value||opportunityType(r)===$("submission-type").value)&&(`${r.name} ${r.category} ${r.label} ${r.parent||""} ${typeLabel(r)}`.toLowerCase().includes($('search').value.toLowerCase())));
 rows.sort((a,b)=>(a.status==='verified'?0:1)-(b.status==='verified'?0:1)||sortDeadline(a)-sortDeadline(b)||a.name.localeCompare(b.name));
 $('count').textContent=`${rows.length} opportunities`;$('watched').textContent=watch.size;$('upcoming').textContent=data.filter(r=>r.status==='verified').reduce((n,r)=>n+upcoming(r).length,0);
 $('cards').innerHTML=rows.map(r=>{const next=(opportunityType(r)==='conference'?upcoming(r):submissionUpcoming(r))[0],days=next?Math.ceil((Date.parse(next.utc)-Date.now())/86400000):null;return `<article class="card"><div class="card-top"><span class="tag">${esc(r.category)} · ${esc(typeLabel(r))}</span><button class="star" data-name="${esc(r.name)}" aria-label="${watch.has(r.name)?'Remove':'Add'} ${esc(r.name)} ${watch.has(r.name)?'from':'to'} watchlist" aria-pressed="${watch.has(r.name)}">${watch.has(r.name)?'★':'☆'}</button></div><h2>${esc(r.label)} <span class="year">${r.year}</span></h2>${r.parent?`<p class="note">At ${esc(r.parent)} ${esc(r.year)}</p>`:''}<div><span class="status ${r.status}">${({verified:'Officially verified',unknown:r.announced_date?'Official date · cutoff TBD':'Awaiting announcement',unverified:'Needs verification',estimated:'Provisional / estimated · not confirmed'})[r.status]}</span></div><div class="countdown">${submissionStatus(r)?esc(submissionStatus(r)):r.announced_date?`${esc(r.announced_date)}${r.announced_timezone?` ${esc(r.announced_timezone)}`:""} · exact cutoff TBD${dateUpcoming(r)?"":" · passed"}`:days!==null?`${days} day${days===1?'':'s'} left`:r.deadlines.length?'Submissions closed':'Date to be announced'}</div>${r.deadlines.map(d=>`<div class="deadline"><strong>${esc(d.kind)}${Date.parse(d.utc)<Date.now()?' · passed':''}</strong>${esc(fmt.format(new Date(d.utc)))}<small>Official: ${esc(d.local)} ${esc(d.timezone)}</small></div>`).join('')}<p class="note">${esc(r.note)}</p><div class="source">${safeURL(r.source)?`<a href="${esc(safeURL(r.source))}" target="_blank" rel="noopener">Official CFP / source</a>`:''}<small>${r.verified_on?`Last checked ${r.verified_on}`:'Not yet checked against official CFP'}</small></div></article>`}).join('')||'<p>No matching opportunities. Try another filter.</p>';
 document.querySelectorAll('.star').forEach(b=>b.onclick=()=>{watch.has(b.dataset.name)?watch.delete(b.dataset.name):watch.add(b.dataset.name);try{localStorage.setItem('research-watchlist',JSON.stringify([...watch]));}catch{}render();});
}
for(const id of ['search','category','collection','timezone','past','verified','submission-type','awaiting-cfp'])$(id).addEventListener('input',render);
const selectedFeed=()=>new URL($('calendar-feed').value,location.href).href;
function updateCalendarLink(){ $('subscribe').href=selectedFeed().replace(/^https?:/,'webcal:'); $('copy').textContent='Copy calendar URL'; }
$('calendar-feed').addEventListener('change',updateCalendarLink);updateCalendarLink();
$('copy').onclick=async()=>{const feed=selectedFeed();try{await navigator.clipboard.writeText(feed);$('copy').textContent='Calendar URL copied';}catch{prompt('Copy this subscription URL',feed);}};
$('download').onclick=async()=>{const response=await fetch('deadlines.ics');const all=await response.text();const ids=new Set(data.filter(r=>watch.has(r.name)||watch.has(r.parent)).flatMap(r=>r.deadlines.map(d=>`${r.calendar_id||r.id}-${d.kind}@research-deadlines`)));const events=(all.match(/BEGIN:VEVENT[\s\S]*?END:VEVENT/g)||[]).filter(e=>[...ids].some(id=>e.replace(/\r?\n[ \t]/g,'').includes(`UID:${id}\r` )||e.replace(/\r?\n[ \t]/g,'').includes(`UID:${id}\n`)));const ics='BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Research Deadlines//EN\r\n'+events.join('\r\n')+'\r\nEND:VCALENDAR\r\n';const url=URL.createObjectURL(new Blob([ics],{type:'text/calendar'}));const a=document.createElement('a');a.href=url;a.download='my-research-deadlines.ics';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
fetch('data.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('Data unavailable');return r.json()}).then(payload=>{data=payload.conferences;for(const group of [...new Set(data.map(r=>r.category))].sort()){const opt=document.createElement('option');opt.value=group;opt.textContent=group;$('category').append(opt);}$('updated').textContent=`Built ${new Date(payload.built_at).toLocaleDateString()}`;render();setInterval(render,60000);}).catch(()=>{$('cards').textContent='Unable to load deadlines. Please refresh or check the repository.';});
