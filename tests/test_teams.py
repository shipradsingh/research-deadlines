import unittest,sys
from pathlib import Path
from datetime import datetime,timezone
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from teams_remind import due_reminders,card_payload,send
class TeamsTests(unittest.TestCase):
    def setUp(self):
        self.row=dict(id='qec2027',name='QEC',label='QEC',year=2027,status='verified',tailcut=True,verified_on='2026-12-05',source='https://qec-conference.org/2027/call/',note='Talk submission',deadlines=[dict(kind='talk',utc='2027-01-23T11:59:00+00:00',local='2027-01-22 23:59',timezone='AoE')])
        self.now=datetime(2027,1,16,14,17,tzinfo=timezone.utc)
    def test_due_and_deduplication(self):
        due=due_reminders([self.row],set(),self.now)
        self.assertEqual(due[0][3],7)
        self.assertEqual(due_reminders([self.row],{due[0][0]},self.now),[])
    def test_unverified_and_collection(self):
        self.row['status']='estimated';self.assertEqual(due_reminders([self.row],set(),self.now),[])
        self.row['status']='verified';self.row['tailcut']=False
        self.assertEqual(due_reminders([self.row],set(),self.now,'tailcut'),[])
    def test_card_mountain_time(self):
        card=card_payload(self.row,self.row['deadlines'][0],7)['attachments'][0]['content']
        self.assertIn('04:59 AM MST',card['body'][1]['facts'][0]['value'])
        self.assertEqual(card['actions'][0]['url'],self.row['source'])
    def test_failure_does_not_expose_webhook(self):
        with patch('urllib.request.urlopen',side_effect=RuntimeError('https://secret.example/token')):
            with self.assertRaises(RuntimeError) as error:send('https://secret.example/token',{})
        self.assertNotIn('secret.example',str(error.exception))
if __name__=='__main__':unittest.main()
