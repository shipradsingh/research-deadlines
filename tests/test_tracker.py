import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build import utc,calendar
class TrackerTests(unittest.TestCase):
 def test_aoe_crosses_date(self):self.assertEqual(utc('2027-01-22 23:59','AoE'),'2027-01-23T11:59:00+00:00')
 def test_mountain_dst(self):
  self.assertEqual(utc('2027-01-01 12:00','America/Denver'),'2027-01-01T19:00:00+00:00')
  self.assertEqual(utc('2027-07-01 12:00','America/Denver'),'2027-07-01T18:00:00+00:00')
 def test_unverified_excluded(self):self.assertNotIn('VEVENT',calendar([{'status':'unverified'}]))
 def test_calendar_reminders_and_folding(self):
  r=dict(status='verified',id='qec27',name='QEC',label='QEC',year=2027,verified_on='2026-12-05',source='https://example.org/'+100*'a',deadlines=[{'kind':'paper','utc':'2027-01-23T11:59:00+00:00'}])
  result=calendar([r]);self.assertEqual(result.count('BEGIN:VALARM'),5);self.assertIn('DTSTART:20270123T115900Z',result);self.assertTrue(all(len(line.encode())<=75 for line in result.split('\r\n')))
if __name__=='__main__':unittest.main()
