import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from discover_opportunities import candidates

class DiscoveryTests(unittest.TestCase):
    def test_links(self):
        body = ('<a href="/posters">Call for Posters</a>'
                '<a href="/workshops">Workshops</a>'
                '<a href="/workshop-proposals">Workshop proposals</a>'
                '<a href="mailto:poster@example.org">Poster contact</a>')
        result = candidates('https://example.org/', body)
        self.assertEqual({x['source'] for x in result}, {'https://example.org/posters', 'https://example.org/workshops'})
        self.assertTrue(all(x['status'] == 'candidate_only' for x in result))
    def test_duplicates(self):
        self.assertEqual(len(candidates('https://example.org/', '<a href="/poster#x">Poster</a><a href="/poster#y">Poster</a>')), 1)
