"""Unit tests for build-time tools (no browser)."""
import os, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools")); sys.path.insert(0, ROOT)
import codes, policy_scan, build, validate_github


class Codes(unittest.TestCase):
    def test_barcode_checksum_and_label(self):
        s = codes.code128_svg("ARH-2026.11.22.18")
        self.assertIn('aria-label="Barcode (Code 128): ARH-2026.11.22.18"', s)
        self.assertEqual(s.count("<rect"), 1 + 3 * (len("ARH-2026.11.22.18") + 3) + 1)  # background + 3 bars per symbol, stop has 4

    def test_barcode_rejects_non_ascii(self):
        with self.assertRaises(ValueError): codes.code128_svg("ARH–1")

    def test_qr_label_escaped(self):
        self.assertIn("&lt;x&gt;", codes.qr_svg("<x>"))


class Policy(unittest.TestCase):
    def test_selftest(self): self.assertTrue(policy_scan.selftest())

    def test_uid_not_an_address(self):
        self.assertEqual(policy_scan.check_text("a", "UID:csa-deadline-2026@recognition-portfolio.gov.uk"), [])


class Build(unittest.TestCase):
    def test_scan_word_boundary(self):
        os.environ["NAME_SCAN_LIST"] = "w:qzxwordv\nTesty Fixtureson"
        try:
            self.assertEqual(build.scan("aqzxwordvb only"), 0)
            with self.assertRaises(SystemExit): build.scan("met Testy Fixtureson")
            with self.assertRaises(SystemExit): build.scan("mr qzxwordv")
        finally:
            del os.environ["NAME_SCAN_LIST"]

    def test_scan_not_run(self):
        os.environ.pop("NAME_SCAN_LIST", None); os.environ.pop("NAME_SCAN_FILE", None)
        self.assertEqual(build.scan("anything"), -1)  # no data given: nothing to check names against

    def test_name_guard_runs_without_the_list(self):
        os.environ.pop("NAME_SCAN_LIST", None); os.environ.pop("NAME_SCAN_FILE", None)
        self.assertEqual(build.scan("Civil Service Awards", {"public_winners": []}), 0)
        with self.assertRaises(SystemExit): build.scan("Contact Priya Raman", {"public_winners": []})

    def test_name_guard_selftest(self):
        sys.path.insert(0, os.path.join(ROOT, "tools")); import name_guard
        self.assertTrue(name_guard.selftest())

    def test_meta_has_no_email(self):
        import json
        d = json.load(open(os.path.join(ROOT, "data/portal-data.json"), encoding="utf8"))
        self.assertEqual(policy_scan.check_text("meta", build.head_meta(d)), [])


class CodeqlSteps(unittest.TestCase):
    """Dependabot raised CodeQL init and analyze as separate pull requests (#33, #35); each failed (14 Dec 2026)."""
    A, B = "a" * 40, "b" * 40
    GROUP = '{ groups: { codeql: { patterns: ["github/codeql-action*"] } } }'

    def wf(self, init, analyze):
        return {"codeql.yml": "uses: github/codeql-action/init@%s\nuses: github/codeql-action/analyze@%s\n" % (init, analyze)}

    def test_matching_and_grouped_passes(self):
        self.assertEqual(validate_github.codeql_problems(self.wf(self.A, self.A), self.GROUP), [])

    def test_negative_split_versions_fail(self):
        self.assertTrue(validate_github.codeql_problems(self.wf(self.A, self.B), self.GROUP))

    def test_negative_missing_group_fails(self):
        self.assertTrue(validate_github.codeql_problems(self.wf(self.A, self.A), "version: 2"))


if __name__ == "__main__":
    unittest.main(verbosity=1)
