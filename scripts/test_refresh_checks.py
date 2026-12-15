import unittest
from pathlib import Path

from abstract_grounding import UNSUPPLIED_SUMMARY, summary_issues
from check_notes import check_library_record


class RefreshChecks(unittest.TestCase):
    def test_compact_summary(self):
        text = '## Abstract\nSample A.\n## 방법론\n- [synthesis] A | Abstract quote: "Sample A."'
        self.assertEqual(summary_issues(text), [])
        self.assertTrue(summary_issues(text + "\n## 방법론\n"))
        self.assertTrue(summary_issues(text + "\n" + text.splitlines()[-1]))

    def test_missing_evidence_is_not_a_template(self):
        self.assertTrue(summary_issues(f"## 방법론\n{UNSUPPLIED_SUMMARY}\n## 주요 기여\n{UNSUPPLIED_SUMMARY}"))

    def test_missing_abstract(self):
        for text, issue in [("", "claims a missing"), ("## Abstract\n", "empty or duplicate")]:
            errors = check_library_record(Path("a.md"), Path("."), text, {"reviewed_scope": "abstract captured"})
            self.assertTrue(any(issue in error for error in errors))

    def test_selected_pdf_passages_use_structure_checks_without_abstract_quotes(self):
        text = "## 방법론\n- [synthesis] Result | PDF p. 1"
        self.assertEqual(summary_issues(text, check_quotes=False), [])
        self.assertTrue(summary_issues(text + "\n" + UNSUPPLIED_SUMMARY, check_quotes=False))
