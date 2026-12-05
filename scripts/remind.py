"""Send verified deadline reminders through authenticated SMTP, with durable deduplication."""
import os,json,smtplib,ssl
from pathlib import Path
from datetime import datetime,timezone
from email.message import EmailMessage
ROOT=Path(__file__).resolve().parents[1]
def main():
 keys=['SMTP_HOST','SMTP_USER','SMTP_PASSWORD','EMAIL_FROM','EMAIL_TO']
 if not all(os.getenv(k) for k in keys): print('Email not activated: SMTP sender secrets are incomplete.');return
 state_path=ROOT/'monitor-state.json'; state=json.loads(state_path.read_text()) if state_path.exists() else {}; sent=set(state.get('sent',[]));now=datetime.now(timezone.utc)
 due=[]
 for r in json.loads((ROOT/'dist/data.json').read_text())['conferences']:
  if r['status']!='verified':continue
  if os.getenv('EMAIL_COLLECTION','tailcut')=='tailcut' and not r['tailcut']:continue
  for d in r['deadlines']:
   days=(datetime.fromisoformat(d['utc']).date()-now.date()).days
   key=f"{r['id']}:{d['kind']}:{d['utc']}:{days}"
   if days in (60,30,14,7,1) and key not in sent:due.append((key,f"{r['label']} {r['year']} — {d['kind']} in {days} days\nDeadline: {d['local']} {d['timezone']}\n{r['source']}"))
 if not due:print('No reminders due.');return
 msg=EmailMessage();msg['From']=os.environ['EMAIL_FROM'];msg['To']=os.environ['EMAIL_TO'];msg['Subject']='Research Deadlines: upcoming submissions';msg.set_content('\n\n'.join(x[1] for x in due))
 with smtplib.SMTP(os.environ['SMTP_HOST'],int(os.getenv('SMTP_PORT','587')),timeout=30) as smtp:
  smtp.starttls(context=ssl.create_default_context());smtp.login(os.environ['SMTP_USER'],os.environ['SMTP_PASSWORD']);smtp.send_message(msg)
 state['sent']=sorted(sent|{x[0] for x in due});state_path.write_text(json.dumps(state,indent=2));print(f'Sent {len(due)} reminders.')
if __name__=='__main__':main()
