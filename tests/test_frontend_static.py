from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class FrontendStaticTests(unittest.TestCase):
    def test_daily_reminder_modal_exists_with_three_actions(self):
        html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")

        self.assertIn('id="dailyReminder"', html)
        self.assertIn('id="questionnairePage"', html)
        self.assertIn('id="closeQuestionnaire"', html)
        self.assertIn('id="alreadyFilledToday"', html)
        self.assertIn('id="fillNow"', html)
        self.assertIn('id="remindLater"', html)

    def test_record_questionnaire_uses_choice_controls_only(self):
        html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
        start = html.index('<form id="recordForm"')
        end = html.index("</form>", start)
        form_html = html[start:end]

        self.assertNotIn("<textarea", form_html)
        self.assertNotIn('type="number"', form_html)
        self.assertGreaterEqual(form_html.count("<select"), 7)

    def test_user_page_hides_implementation_details(self):
        html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
        js = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")

        for phrase in ["AI 分析层", "规则风险引擎", "AI 报告生成", "AI 模型生成", "规则模板生成"]:
            self.assertNotIn(phrase, html)
            self.assertNotIn(phrase, js)


if __name__ == "__main__":
    unittest.main()
