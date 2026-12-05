"""Bounded discovery of workshop/poster CFP links. Candidates require human review."""
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, urldefrag
import re

HUBS = {
    'https://www.asplos-conference.org/',
    'https://www.asplos-conference.org/asplos2027/workshops-and-tutorials/',
    'https://hpca-conf.org/2027/',
    'https://conf.researchr.org/home/hpca-cgo-ppopp-cc-2027',
    'https://2027.cgo.org/track/cgo-2027-workshops-and-tutorials',
    'https://www.sigarch.org/',
    'https://www.iscaconf.org/',
    'https://www.microarch.org/',
    'https://qipconference.org/2027/',
    'https://qce.quantum.ieee.org/2026/',
    'https://qec-conference.org/2027/call/',
    'https://www.fccm.org/',
    'https://iclr.cc/Conferences/2027/Dates',
    'https://isc-hpc.com/submissions/',
    'https://hpcclab.org/ccgrid27/',
    'https://hpcasia2027.org/2027/',
    'https://www.hpcasia2027.org/2027/pages_submission/call_for_posters.vm',
}
PATTERN = re.compile(r'workshop|poster|student.research.competition|late.breaking|work.in.progress|extended.abstract', re.I)
PROPOSAL = re.compile(r'(workshop|tutorial).{0,24}proposal|proposal.{0,24}(workshop|tutorial)|call.for.workshops.and.tutorials', re.I)
class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.href = None; self.parts = []; self.links = []
    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.href = dict(attrs).get('href'); self.parts = []
    def handle_data(self, data):
        if self.href is not None: self.parts.append(data)
    def handle_endtag(self, tag):
        if tag == 'a' and self.href is not None:
            self.links.append((self.href, ' '.join(' '.join(self.parts).split())))
            self.href = None

def candidates(base, html):
    parser = Links(); parser.feed(html)
    found = {}
    for href, label in parser.links:
        try:
            url = urldefrag(urljoin(base, href))[0]
            parsed = urlsplit(url)
            if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password or url == base:
                continue
        except ValueError:
            continue
        text = label + ' ' + parsed.path
        if not PATTERN.search(text) or PROPOSAL.search(text): continue
        found[url] = {'source': url, 'label': label[:250] or parsed.path[:250], 'found_on': base,
                      'status': 'candidate_only', 'detail': 'Check edition, track, eligibility, submission status, date and timezone. Not a verified deadline.'}
        if len(found) >= 50: break
    return list(found.values())
