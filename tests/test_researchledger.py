import csv
from pathlib import Path
import tempfile
import unittest

from researchledger import init_project, validate, preview_digest

class TestLedger(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "project"
        init_project(self.path, "computational")

    def append(self, name, row):
        with (self.path / (name + ".csv")).open("a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(row)

    def seal(self, name, key, field, rid):
        p = self.path / (name + ".csv")
        with p.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            fields = reader.fieldnames
            rows = list(reader)
        value = preview_digest(self.path, rid)
        for row in rows:
            if row[key] == rid:
                row[field] = value
        with p.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fields)
            writer.writeheader()
            writer.writerows(rows)

    def evidence(self, status="verified"):
        self.append("evidence", ["E001", "synthetic-data", "row 1", "computational",
                    "Synthetic observation", "fixture", "not real data", status,
                    "Fixture reviewer", "2026-12-06", ""])
        if status == "verified" and len((self.path / "evidence.csv").read_text().splitlines()) == 2:
            self.seal("evidence", "evidence_id", "verified_digest", "E001")

    def claim(self, evidence="E001", status="approved"):
        self.append("claims", ["C001", "Synthetic claim", "observation", evidence,
                    "fixture", status, "Fixture reviewer", "2026-12-06", ""])
        if status == "approved":
            try:
                self.seal("claims", "claim_id", "approved_digest", "C001")
            except KeyError:
                pass

    def test_empty_project(self):
        self.assertEqual(validate(self.path), [])
        self.assertTrue(validate(self.path, release=True))
        self.assertIn("computational", (self.path / "protocol.md").read_text())

    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):
            init_project(self.path, "literature")

    def test_all_modes(self):
        for mode in ("literature", "experimental"):
            p = Path(self.tmp.name) / mode
            init_project(p, mode)
            self.assertEqual(validate(p), [])
            self.assertIn(mode, (p / "protocol.md").read_text())

    def test_missing_evidence(self):
        self.claim()
        self.assertTrue(any("unknown evidence" in e for e in validate(self.path)))

    def test_unverified_evidence(self):
        self.evidence("pending")
        self.claim()
        self.assertTrue(any("unverified evidence" in e for e in validate(self.path)))

    def test_duplicate_ids(self):
        self.evidence()
        self.evidence()
        self.assertTrue(any("duplicate ID" in e for e in validate(self.path)))

    def test_unknown_manuscript_claim(self):
        (self.path / "manuscript.md").write_text("[CLAIM:C999]")
        self.assertTrue(any("unknown claim" in e for e in validate(self.path)))

    def test_release_fixture(self):
        self.evidence()
        self.claim()
        (self.path / "manuscript.md").write_text("Synthetic observation. [CLAIM:C001]")
        (self.path / "protocol.md").write_text("Status: approved (synthetic fixture)")
        self.assertEqual(validate(self.path, release=True), [])
        self.append("contradictions", ["D001", "E001", "fixture", "open", ""])
        self.assertTrue(any("open issue" in e for e in validate(self.path, release=True)))

    def test_malformed_row(self):
        self.append("claims", ["C001"])
        self.assertTrue(any("malformed row" in e for e in validate(self.path)))

    def test_missing_approval_date(self):
        self.evidence()
        self.append("claims", ["C001","Synthetic claim","observation","E001","","approved","Reviewer","",""])
        self.assertTrue(any("ISO date" in e for e in validate(self.path)))

    def test_evidence_edit_invalidates_both_digests(self):
        self.evidence()
        self.claim()
        self.assertEqual(validate(self.path), [])
        p = self.path / "evidence.csv"
        p.write_text(p.read_text().replace("Synthetic observation", "Changed observation"))
        errors = validate(self.path)
        self.assertTrue(any("stale or missing evidence" in e for e in errors))
        self.assertTrue(any("stale or missing claim" in e for e in errors))
        self.seal("evidence", "evidence_id", "verified_digest", "E001")
        self.assertTrue(any("stale or missing claim" in e for e in validate(self.path)))

    def test_claim_edit_invalidates_approval(self):
        self.evidence()
        self.claim()
        p = self.path / "claims.csv"
        p.write_text(p.read_text().replace("Synthetic claim", "Changed claim"))
        self.assertTrue(any("stale or missing claim" in e for e in validate(self.path)))

    def test_digest_preview_read_only(self):
        self.evidence()
        p = self.path / "evidence.csv"
        before = p.read_bytes()
        self.assertEqual(len(preview_digest(self.path, "E001")), 64)
        self.assertEqual(p.read_bytes(), before)

if __name__ == "__main__":
    unittest.main()
