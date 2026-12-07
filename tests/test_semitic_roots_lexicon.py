"""Regression tests for the kaphtor Semitic-roots lexicon extractor (issues raised on plasma-ai/kaphtor#3)."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))
from build_semitic_roots_lexicon import clean_token, forms


class TestCleanToken(unittest.TestCase):
    def test_editorial_markers_stripped(self):
        self.assertEqual(clean_token('(ʾa-)dām'), 'ʾa-dām')
        self.assertEqual(clean_token('=e-ra-aḫ'), 'e-ra-aḫ')
        self.assertEqual(clean_token('=ka:'), 'ka')
        self.assertEqual(clean_token('mal(i)k'), 'malik')

    def test_placeholders_dropped(self):
        self.assertIsNone(clean_token('=ab-nV'))

    def test_non_lexical_tokens_dropped(self):
        for t in ['Akkadogram', 'Ancient', 'Bonechi', 'AHw.', 'Amarna:', 'names', 'from', 'OAkk.', 'ᵈda-gan', 'dmm']:
            self.assertIsNone(clean_token(t), t)


class TestForms(unittest.TestCase):
    def test_reflex_text(self):
        got = list(forms('nišū from OAkk. on, Akkadogram in Hitt. (CAD N/2 283; AHw 796)'))
        self.assertEqual(got, ['nišū'])
        got = list(forms("ʾabum (Gelb AS 21, 13); ʾabu (Buck 2019, 323); ʾab: (=)a-bu/i/a(=)"))
        self.assertIn('ʾabum', got); self.assertIn('a-bu', got)
        self.assertFalse(any(c.isupper() for g in got for c in g))


if __name__ == '__main__':
    unittest.main()
