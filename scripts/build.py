import json, re, shutil
from pathlib import Path
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
import yaml
ROOT=Path(__file__).resolve().parents[1]
GROUPS={'Quantum Error Correction':['QEC','QEC workshops'], 'Quantum Computing':['QIP','QCE','TQC','QCTiP','QSW','QCS','QCCC'], 'Computer Architecture':['ISCA','MICRO','HPCA','ASPLOS','PACT'], 'Hardware and FPGA':['FPGA','FCCM','FPL','DAC','DATE','ICCAD'], 'AI and Machine Learning':['NeurIPS','ICML','ICLR','AAAI','IJCAI','AISTATS','UAI'], 'Systems and HPC':['MLSys','OSDI','SOSP','EuroSys','SC','HPDC']}
TAIL=['QEC','QCE','ISCA','MICRO','HPCA','ASPLOS','FPGA','FCCM']
def utc(value,tz):
    dt=datetime.fromisoformat(str(value))
    if dt.tzinfo: return dt.astimezone(timezone.utc).isoformat()
    if tz=='AoE': tz='UTC-12'
    m=re.fullmatch(r'UTC([+-])(\d{1,2})(?::(\d{2}))?',tz)
    zone=timezone(timedelta(hours=(1 if m[1]=='+' else -1)*int(m[2]),minutes=(1 if m[1]=='+' else -1)*int(m[3] or 0))) if m else ZoneInfo(tz)
    return dt.replace(tzinfo=zone).astimezone(timezone.utc).isoformat()
def escape(s): return str(s).replace('\\','\\\\').replace('\n','\\n').replace(';','\\;').replace(',','\\,')
def calendar(rows, name="Research Deadlines"):
    lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Research Deadlines//EN','CALSCALE:GREGORIAN',f'X-WR-CALNAME:{escape(name)}']
    for r in rows:
        if r['status']!='verified': continue
        for d in r['deadlines']:
            stamp=datetime.fromisoformat(d['utc']).strftime('%Y%m%dT%H%M%SZ')
            lines += ['BEGIN:VEVENT',f"UID:{r.get('calendar_id',r['id'])}-{d['kind']}@research-deadlines",f"DTSTAMP:{r['verified_on'].replace('-','')}T000000Z",f'DTSTART:{stamp}',f"SUMMARY:{escape(r['label'])} {r['year']} — {d['kind']}",f"DESCRIPTION:{escape(r['source'])}",f"URL:{r['source']}"]
            for days in (60,30,14,7,1): lines += ['BEGIN:VALARM',f'TRIGGER:-P{days}D','ACTION:DISPLAY',f"DESCRIPTION:{escape(r['name'])} deadline in {days} days",'END:VALARM']
            lines += ['END:VEVENT']
    lines+=['END:VCALENDAR']
    # RFC 5545 folding, respecting UTF-8 octets.
    folded=[]
    for line in lines:
        chunk=''
        for char in line:
            if len((chunk+char).encode())>74: folded.append(chunk); chunk=' '
            chunk+=char
        folded.append(chunk)
    return '\r\n'.join(folded)+'\r\n'
def build():
    rows={}
    lookup={n.lower():(n,g) for g,names in GROUPS.items() for n in names}
    paths=list((ROOT/'_data/conferences').glob('*.yml'))+[ROOT/'tracker/ai-upstream.yml']
    for path in paths:
        for r in yaml.safe_load(path.read_text()) or []:
            name=re.split(r'\s*\(',str(r.get('title','')))[0].strip()
            if name.lower() not in lookup or int(r.get('year',0))<2026: continue
            name,group=lookup[name.lower()]; rid=str(r.get('id',name+str(r['year'])))
            if rid in rows: continue
            ds=[]
            for key,kind in [('abstract_deadline','abstract'),('deadline','paper')]:
                try: ds.append(dict(kind=kind,local=str(r[key]),timezone=r.get('timezone',''),utc=utc(r[key],r.get('timezone',''))))
                except (KeyError,ValueError,TypeError): pass
            rows[rid]=dict(id=rid,name=name,label=r['title'],year=int(r['year']),category=group,status='estimated' if 'TBD' in r.get('sub',[]) else 'unverified',source=r.get('link',''),verified_on=None,deadlines=ds,note='Imported from '+('AI Deadlines' if 'ai-upstream' in str(path) else 'CASYS')+'; official verification pending.',tailcut=name in TAIL)
    for group,names in GROUPS.items():
        for name in names:
            if not any(r['name']==name and r['year']==2027 for r in rows.values()):
                rid=name.lower().replace(' ','-')+'2027'; rows[rid]=dict(id=rid,name=name,label=name,year=2027,category=group,status='unknown',source='',verified_on=None,deadlines=[],note='No verified deadline recorded yet.',tailcut=name in TAIL)
    overrides=ROOT/'tracker/verified.json'
    overrides_data=json.loads(overrides.read_text()) if overrides.exists() else []
    for r in overrides_data:
        for rid in list(rows):
            if rows[rid]['name']==r['name'] and rows[rid]['year']==r['year']: del rows[rid]
    for r in overrides_data:
        assert r['status']!='verified' or (r['source'].startswith('https://') and r['verified_on'] and r['deadlines'])
        for d in r['deadlines']: d['utc']=utc(d['local'],d['timezone'])
        r['tailcut']=r['name'] in TAIL; rows[r['id']]=r
    # Independent tracks never replace their parent conference or other tracks.
    extra=ROOT/'tracker/opportunities.json'
    for r in json.loads(extra.read_text()) if extra.exists() else []:
        assert r['opportunity_type'] in ('workshop','poster')
        assert r['parent'] and r['category'] in GROUPS and r['id'] not in rows
        assert r['status']!='verified' or (r['source'].startswith('https://') and r['verified_on'] and r['deadlines'])
        for d in r['deadlines']: d['utc']=utc(d['local'],d['timezone'])
        r['tailcut']=r['name'] in TAIL or r['parent'] in TAIL
        rows[r['id']]=r
    for r in rows.values():
        r.setdefault('opportunity_type','workshop' if r['name'] in ('QCCC','QEC workshops') else 'conference')
    data=sorted(rows.values(),key=lambda x:(x['year'],x['name']))
    out=ROOT/'dist'; out.mkdir(exist_ok=True)
    for file in (ROOT/'tracker').glob('*'):
        if file.suffix in ('.html','.js','.css'): shutil.copy(file,out/file.name)
    import hashlib
    html_path=out/'index.html'
    html=html_path.read_text()
    for asset in ('app.js','style.css'):
        path=out/asset
        if path.exists():
            version=hashlib.sha256(path.read_bytes()).hexdigest()[:12]
            html=html.replace('"'+asset+'"','"'+asset+'?v='+version+'"')
    html_path.write_text(html)
    (out/'data.json').write_text(json.dumps({'built_at':datetime.now(timezone.utc).isoformat(),'conferences':data},indent=2))
    # Keep the old project-specific feed working for existing subscribers.
    (out/'deadlines.ics').write_bytes(calendar(data).encode())
    (out/'tailcut.ics').write_bytes(calendar([r for r in data if r['tailcut']]).encode())
    subject_feeds = {
        'quantum': ('Quantum computing and QEC', {'Quantum Error Correction', 'Quantum Computing'}),
        'qec': ('Quantum error correction', {'Quantum Error Correction'}),
        'architecture': ('Computer architecture', {'Computer Architecture'}),
        'hardware': ('Hardware and FPGA', {'Hardware and FPGA'}),
        'ai': ('AI and machine learning', {'AI and Machine Learning'}),
        'systems': ('Systems and HPC', {'Systems and HPC'}),
    }
    for slug, (label, categories) in subject_feeds.items():
        subset = [r for r in data if r['category'] in categories]
        (out/(slug+'.ics')).write_bytes(calendar(subset, 'Research Deadlines - '+label).encode())
    (out/'.nojekyll').touch()
    print(f'Built {len(data)} editions; {sum(r["status"]=="verified" for r in data)} verified.')
if __name__=='__main__': build()
