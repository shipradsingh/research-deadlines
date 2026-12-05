"""Deliver verified deadline reminders to a Teams Workflows webhook."""
import hashlib,json,os,urllib.request
from datetime import datetime,timezone
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]

def due_reminders(rows,sent,now,collection='all'):
    due=[]
    for row in rows:
        if row['status']!='verified' or (collection=='tailcut' and not row['tailcut']):continue
        for deadline in row['deadlines']:
            when=datetime.fromisoformat(deadline['utc'])
            days=(when.date()-now.date()).days
            key=f"{row['id']}:{deadline['kind']}:{deadline['utc']}:{days}"
            if when>now and days in (60,30,14,7,1) and key not in sent:
                due.append((key,row,deadline,days))
    return due

def card_payload(row,deadline,days):
    mountain=datetime.fromisoformat(deadline['utc']).astimezone(ZoneInfo('America/Denver')).strftime('%b %d, %Y, %I:%M %p %Z')
    return {'type':'message','attachments':[{'contentType':'application/vnd.microsoft.card.adaptive','contentUrl':None,'content':{
        '$schema':'http://adaptivecards.io/schemas/adaptive-card.json','type':'AdaptiveCard','version':'1.2',
        'body':[
            {'type':'TextBlock','text':f"{row['label']} {row['year']} · {deadline['kind']} in {days} days",'weight':'Bolder','size':'Medium','wrap':True},
            {'type':'FactSet','facts':[{'title':'Mountain Time','value':mountain},{'title':'Official cutoff','value':f"{deadline['local']} {deadline['timezone']}"},{'title':'Last verified','value':row['verified_on']}]},
            {'type':'TextBlock','text':row.get('note',''),'wrap':True}
        ],'actions':[{'type':'Action.OpenUrl','title':'Official CFP','url':row['source']},{'type':'Action.OpenUrl','title':'Research Deadlines','url':'https://shipradsingh.github.io/research-deadlines/'}]
    }}]}

def send(webhook,payload):
    if not webhook.startswith('https://'):raise ValueError('Teams webhook must use HTTPS')
    request=urllib.request.Request(webhook,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'},method='POST')
    # Do not print exceptions containing the credential-bearing webhook URL.
    try:
        with urllib.request.urlopen(request,timeout=30) as response:
            if not 200<=response.status<300:raise RuntimeError('Teams request not accepted')
    except Exception as error:
        raise RuntimeError(f'Teams delivery failed ({type(error).__name__}); inspect the workflow connection. Webhook URL omitted.') from None

def main():
    webhook=os.getenv('TEAMS_WEBHOOK_URL','')
    if not webhook:print('Teams not activated: TEAMS_WEBHOOK_URL secret is missing.');return
    path=ROOT/'monitor-state.json';state=json.loads(path.read_text()) if path.exists() else {}
    # Separate deduplication from email, and reset it when the destination changes.
    destination=hashlib.sha256(webhook.encode()).hexdigest()[:20]
    sent=set(state.get('teams_sent',{}).get(destination,[]))
    rows=json.loads((ROOT/'dist/data.json').read_text())['conferences']
    due=due_reminders(rows,sent,datetime.now(timezone.utc),os.getenv('TEAMS_COLLECTION','all'))
    for key,row,deadline,days in due:
        send(webhook,card_payload(row,deadline,days))
        sent.add(key)
        state.setdefault('teams_sent',{})[destination]=sorted(sent)
        path.write_text(json.dumps(state,indent=2))
    print(f'Teams webhook accepted {len(due)} reminder(s). Check Teams workflow run history to confirm posting.')
if __name__=='__main__':main()
