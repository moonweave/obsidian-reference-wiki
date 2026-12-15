import tempfile
import unittest
from pathlib import Path

from abstract_grounding import PENDING_SUMMARY, summary_issues
from check_notes import check


ABSTRACT = "A device bends under DC. Under 19 Hz AC the amplitude is 5.9 mm."


class AbstractGrounding(unittest.TestCase):
    def library(self, root, summary, status="partial", basis="abstract"):
        (root / "research").mkdir()
        path = root / "research/paper.md"
        path.write_text(
            "---\ntype: reference-record\nreference_kind: paper\n"
            f"review_status: {status}\nsummary_basis: {basis}\n"
            "canonical_location: zotero:item\nreviewed_scope: abstract only\n"
            "unreviewed_scope: remaining full text\nsource_text_basis: supplied-excerpt\n"
            "source_text_status: not supplied\nsource_text_storage: not supplied\n---\n"
            f"## Abstract\n{ABSTRACT}\n\n{summary}\n\n"
            "## Extraction and review trace\n- Abstract captured; full text not reviewed.\n"
        )
        return path

    def test_library_check_rejects_unquoted_active_legacy_claim(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.library(root, "## 방법론\n- Optical or laser displacement sensor measured bending.")
            result = check(root, expected_sources=1, library_scope="research")
            self.assertTrue(any("supporting quote" in e for e in result["errors"]))

    def test_quote_must_occur_in_source_and_cannot_be_empty(self):
        for quote in ["Optical or laser displacement sensor", " "]:
            text = f'## Abstract\n{ABSTRACT}\n## 방법론\n- [synthesis] Test. | Abstract quote: "{quote}"\n'
            self.assertTrue(summary_issues(text))

    def test_history_is_excluded_but_a_mixed_active_section_fails(self):
        text = f'## Abstract\n{ABSTRACT}\n## 주요 기여\n- [synthesis] A device bends. | Abstract quote: "A device bends under DC."\n'
        history = "\n## Historical legacy summary\n### Historical — 방법론\n- Legacy unquoted claim.\n"
        self.assertEqual(summary_issues(text + history), [])
        self.assertTrue(summary_issues(text + "- Legacy unquoted claim.\n" + history))

    def test_wrapped_unquoted_prose_cannot_hide_after_a_valid_bullet(self):
        text = f'## Abstract\n{ABSTRACT}\n## 주요 기여\n- [synthesis] A device bends. | Abstract quote: "A device bends under DC."\nUnsupported further claim.\n'
        self.assertTrue(summary_issues(text))

    def test_interpretation_requires_explicit_boundary(self):
        self.assertTrue(summary_issues("## 내 연구와의 연결\n- Improves all actuator systems.\n"))
        self.assertEqual(summary_issues("## 내 연구와의 연결\n- [synthesis] AI interpretation (unverified): A reading candidate.\n"), [])

    def test_pending_review_is_distinct_from_information_absent_in_abstract(self):
        self.assertEqual(summary_issues("## 주요 기여\n" + PENDING_SUMMARY + "\n"), [])

    def test_fenced_examples_are_not_active_summaries(self):
        self.assertEqual(summary_issues("```md\n## 방법론\n- Example without quote.\n```\n"), [])

    def test_capture_cannot_hide_a_summary_behind_summary_basis_none(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.library(root, "## 방법론\n- Legacy claim.\n", status="not-reviewed", basis="none")
            self.assertTrue(any("must not carry a summary" in e for e in check(root, library_scope="research")["errors"]))

    def test_real_quote_does_not_prove_the_paraphrase_is_true(self):
        text = f'## Abstract\n{ABSTRACT}\n## 주요 기여\n- [synthesis] Unsupported simultaneity. | Abstract quote: "A device bends under DC."\n'
        self.assertEqual(summary_issues(text), [])  # Semantic source review is still required.


if __name__ == "__main__":
    unittest.main()
