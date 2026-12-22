import pathlib
import re
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
MERGED_DIR = ROOT / "docs" / "data" / "extracted" / "opencode-merged"


class OpenCodeRuleCardTests(unittest.TestCase):
    def test_all_merged_pages_have_rule_cards_and_exception(self):
        pages = sorted(MERGED_DIR.rglob("*.html"))
        self.assertEqual(len(pages), 500)

        for page in pages:
            html = page.read_text(encoding="utf-8")
            with self.subTest(page=page.name):
                self.assertEqual(html.count('id="rulecard"'), 1)
                self.assertEqual(html.count('<div class="rule-card-body" id="ruleCardBody">'), 1)
                self.assertEqual(html.count('<div class="rule-cards">'), 1)
                cards = re.findall(r'<div class="rule-card(?: is-answer)?">', html)
                self.assertGreaterEqual(len(cards), 1)
                self.assertLessEqual(len(cards), 4)
                self.assertEqual(html.count('<div class="rule-card is-answer">'), 1)
                self.assertEqual(html.count('<span class="rule-badge answer">本題正解</span>'), 1)
                self.assertEqual(html.count('<div class="rule-exception">'), 1)
                self.assertEqual(html.count('<span class="rule-tag cond">IF</span>'), len(cards))
                self.assertEqual(html.count('<span class="rule-tag then">THEN</span>'), len(cards))

    def test_global_self_test_buttons_hide_and_restore_both_sections(self):
        for page in sorted(MERGED_DIR.rglob("*.html")):
            html = page.read_text(encoding="utf-8")
            with self.subTest(page=page.name):
                self.assertEqual(html.count("遮住口訣自測"), 0)
                self.assertEqual(html.count('id="ruleToggle"'), 1)
                self.assertEqual(html.count('id="ruleCardToggle"'), 1)
                self.assertEqual(html.count('data-rule-toggle aria-controls="ruleBody ruleCardBody"'), 2)
                self.assertIn("function setRuleHidden(hide)", html)
                self.assertIn('document.getElementById("ruleBody")', html)
                self.assertIn('document.getElementById("ruleCardBody")', html)
                self.assertIn("height: document.body.scrollHeight", html)


if __name__ == "__main__":
    unittest.main()
