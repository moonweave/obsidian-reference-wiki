import unittest

from abstract_grounding import sections
from reference_schema import problems, protect, reader_body


class ReaderTests(unittest.TestCase):
    def test_alias_and_example(self):
        body = "~~~\n## 방법론\n~~~\n## 핵심 발견\nvalue\n"
        self.assertEqual([s[0] for s in sections(body)], ["주요 기여"])

    def test_pair_and_personal_boundary(self):
        meta = dict(type="reference-record", review_status="partial", summary_basis="none")
        self.assertTrue(problems(meta, ""))
        meta["summary_basis"] = "sections"
        body = "## 개인 메모\nkeep\n## 주요 기여\nvalue\n"
        updated = reader_body(meta, body)
        protect(body, updated)
        self.assertEqual(updated, reader_body(meta, updated))
        with self.assertRaises(ValueError):
            protect(updated, updated.replace("keep", "lost"), annotations=True)
