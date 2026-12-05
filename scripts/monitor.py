"""Flag source changes; never overwrite reviewed dates. State lives on a separate branch."""
import hashlib,json,re,urllib.request,concurrent.futures
from discover_opportunities import HUBS,candidates
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
def check(url):
 try:
  request=urllib.request.Request(url,headers={'User-Agent':'ResearchDeadlines/1.0 (conference CFP monitoring)'})
  with urllib.request.urlopen(request,timeout=20) as response: body=response.read(3000000).decode('utf-8','replace')
  links=candidates(url,body)
  body=re.sub(r'<(script|style)\b[^>]*>.*?</\1>','',body,flags=re.S|re.I)
  text=re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',body)).strip()
  return url,{'hash':hashlib.sha256(text.encode()).hexdigest(),'checked_at':datetime.now(timezone.utc).isoformat(),'candidates':links}
 except Exception as e: return url,{'error':str(e)}
def main():
 state_path=ROOT/'monitor-state.json';state=json.loads(state_path.read_text()) if state_path.exists() else {};old=state.get('sources',{})
 data=json.loads((ROOT/'dist/data.json').read_text())['conferences']
 urls={r['source'] for r in data if r['source'].startswith('https://')}
 urls.add("https://www.asplos-conference.org/")
 urls.update(HUBS)
 urls.update(['https://raw.githubusercontent.com/casys-kaist/casys-kaist.github.io/gh-pages/_data/conferences/2027.yml','https://raw.githubusercontent.com/abhshkdz/ai-deadlines/gh-pages/_data/conferences.yml'])
 changes=[];new={};discovered={}
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
  for url,result in pool.map(check,sorted(urls)):
   if 'error' in result:
    new[url]=old.get(url,{})
    changes.append({'source':url,'status':'fetch_failed','detail':result['error']})
   else:
    for candidate in result.pop('candidates',[]):
     discovered.setdefault(candidate['source'],candidate)
    new[url]=result
    if old.get(url,{}).get('hash') and old[url]['hash']!=result['hash']:changes.append({'source':url,'status':'changed','detail':'Source content changed; review dates before editing verified.json.'})
 state['sources']=new;state_path.write_text(json.dumps(state,indent=2))
 report={'checked_at':datetime.now(timezone.utc).isoformat(),'sources_checked':len(urls),'review_required':changes,'cfp_candidates':[discovered[u] for u in sorted(discovered) if u not in urls]}
 (ROOT/'dist/monitor-report.json').write_text(json.dumps(report,indent=2))
 print(f'Checked {len(urls)} sources; {len(changes)} require review.')
if __name__=='__main__':main()
