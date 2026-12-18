"""Guard the public read-only Store Boot entry, distinct from Create."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
COMMAND = 'Boot github.com/vincentteuben/PocketOS-Store'
DESTINATION = 'https://vincentteuben.github.io/PocketOS/?app=APPSTORE'


class StoreBootEntryTest(unittest.TestCase):
    def test_readme_boot_precedes_create(self):
        text = (ROOT / 'README.md').read_text(encoding='utf-8')
        boot = text.split('## Boot the PocketOS Store (read-only)', 1)[1]
        boot, create = boot.split('## Create your first app', 1)
        self.assertIn(COMMAND, boot)
        self.assertIn(DESTINATION, boot)
        self.assertIn('Do not start Create', boot)
        self.assertTrue(create.strip())

    def test_llms_boot_precedes_create_and_stops(self):
        text = (ROOT / 'llms.txt').read_text(encoding='utf-8')
        boot = text.split('## Boot — read-only, before Create', 1)[1]
        boot, create = boot.split('## Create — unpublished RAITH web draft', 1)
        self.assertIn(COMMAND, boot)
        self.assertIn('Official destination: ' + DESTINATION, boot)
        self.assertIn('If the command is Boot, stop here', boot)
        self.assertIn('## 1. Concept before code', create)
        self.assertTrue(create.rstrip().endswith('END POCKETOS VANILLA V1'))


if __name__ == '__main__':
    unittest.main()
