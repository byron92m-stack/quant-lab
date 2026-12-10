import re
import unittest
from pathlib import Path


class DashboardLanguageTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]

    def test_dashboard_declares_english(self):
        html = (self.root / "docs/dashboard.html").read_text()
        self.assertIn('<html lang="en">', html)
        self.assertNotIn('lang="es"', html)

    def test_generator_declares_english(self):
        source = (self.root / "research/make_dashboard.py").read_text()
        self.assertIn('<html lang="en">', source)
        self.assertNotIn('<html lang="es">', source)

    def test_dashboard_visible_text_has_no_spanish_accents(self):
        html = (self.root / "docs/dashboard.html").read_text()
        text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        self.assertIsNone(re.search(r"[áéíóúÁÉÍÓÚñÑ¿¡]", text))


if __name__ == "__main__":
    unittest.main()
