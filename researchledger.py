"""ResearchLedger v0.1: structural validation, not scientific verification."""
import argparse
import csv
import datetime
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parent
MODES = {
    "literature": "Record screening, primary sources, quality, contradictory findings and missing full texts.",
    "computational": "Record inputs/checksums, commands, versions, seeds, benchmarks, failures and validation limits.",
    "experimental": "Preserve raw data, sample provenance, instrument settings, controls, replicates and processing.",
}
LEDGERS = {
    "search_log": ("search_id", "S"),
    "screening": ("record_id", "R"),
    "evidence": ("evidence_id", "E"),
    "claims": ("claim_id", "C"),
    "experiments": ("experiment_id", "X"),
    "contradictions": ("contradiction_id", "D"),
    "review_log": ("review_id", "V"),
}

def init_project(path, mode):
    path = Path(path)
    if mode not in MODES:
        raise ValueError("Unknown mode")
    path.mkdir(parents=True, exist_ok=False)
    for source in (ROOT / "templates").iterdir():
        if source.is_file():
            shutil.copyfile(source, path / source.name)
    for name in ("AGENTS.md", "CLAUDE.md"):
        shutil.copyfile(ROOT / name, path / name)
    (path / "prompts").mkdir()
    for source in (ROOT / "prompts").glob("*.md"):
        shutil.copyfile(source, path / "prompts" / source.name)
    protocol = path / "protocol.md"
    protocol.write_text(protocol.read_text(encoding="utf-8").replace(
        "{{MODE}}", mode).replace("{{MODE_REQUIREMENTS}}", MODES[mode]), encoding="utf-8")

def valid_date(value):
    try:
        return datetime.date.fromisoformat(value).isoformat() == value
    except (TypeError, ValueError):
        return False

def validate(path, release=False):
    path = Path(path)
    errors = []
    tables = {}
    for name, (key, prefix) in LEDGERS.items():
        rows = {}
        tables[name] = rows
        filename = name + ".csv"
        try:
            with (ROOT / "templates" / filename).open(encoding="utf-8", newline="") as f:
                expected = next(csv.reader(f))
            with (path / filename).open(encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f, strict=True)
                if reader.fieldnames != expected:
                    errors.append(f"{filename}: wrong header")
                    continue
                for raw in reader:
                    if None in raw or any(v is None for v in raw.values()):
                        errors.append(f"{filename}:{reader.line_num}: malformed row")
                        continue
                    row = {k: v.strip() for k, v in raw.items()}
                    rid = row[key]
                    if not re.fullmatch(prefix + r"[0-9]+", rid) or rid in rows:
                        errors.append(f"{filename}:{reader.line_num}: invalid or duplicate ID {rid!r}")
                        continue
                    rows[rid] = row
        except (OSError, UnicodeError, csv.Error) as exc:
            errors.append(f"{filename}: {exc}")

    def refs(row, field, target, label, required=False):
        ids = [v.strip() for v in row[field].split(";") if v.strip()]
        if required and not ids:
            errors.append(f"{label}: missing {field}")
        if len(ids) != len(set(ids)):
            errors.append(f"{label}: duplicate references in {field}")
        for rid in ids:
            if rid not in tables[target]:
                errors.append(f"{label}: unknown {target} ID {rid}")
        return ids

    for rid, row in tables["screening"].items():
        if row["search_id"] not in tables["search_log"]:
            errors.append(f"{rid}: unknown search ID")
    for rid, row in tables["evidence"].items():
        if row["kind"] not in {"primary", "secondary", "computational", "experimental"}:
            errors.append(f"{rid}: invalid evidence kind")
        if not all(row[k] for k in ("source_id", "locator", "summary")):
            errors.append(f"{rid}: missing source, locator or summary")
        if row["status"] not in {"pending", "verified", "rejected"}:
            errors.append(f"{rid}: invalid evidence status")
        if row["status"] == "verified" and (not row["verified_by"] or not valid_date(row["verified_date"])):
            errors.append(f"{rid}: verification requires human name and ISO date")
    for rid, row in tables["claims"].items():
        if not row["claim"] or row["kind"] not in {"observation", "interpretation", "hypothesis", "limitation"}:
            errors.append(f"{rid}: missing claim or invalid kind")
        if row["status"] not in {"pending", "approved", "rejected"}:
            errors.append(f"{rid}: invalid claim status")
        approved = row["status"] == "approved"
        ids = refs(row, "evidence_ids", "evidence", rid, required=approved)
        if approved:
            if not row["approved_by"] or not valid_date(row["approved_date"]):
                errors.append(f"{rid}: approval requires human name and ISO date")
            for eid in ids:
                if eid in tables["evidence"] and tables["evidence"][eid]["status"] != "verified":
                    errors.append(f"{rid}: unverified evidence {eid}")
    for name, field, target in (("contradictions", "evidence_ids", "evidence"), ("review_log", "claim_ids", "claims")):
        for rid, row in tables[name].items():
            refs(row, field, target, rid, required=(name == "contradictions"))
            if row["status"] not in {"open", "resolved"}:
                errors.append(f"{rid}: invalid issue status")
            if row["status"] == "resolved" and not row["resolution"]:
                errors.append(f"{rid}: missing resolution")
            if release and row["status"] != "resolved":
                errors.append(f"{rid}: open issue blocks release")
    for name in ("protocol.md", "STATE.md", "AGENTS.md", "audit_log.md", "hypotheses.md", "contradictions.md"):
        if not (path / name).is_file():
            errors.append(f"Missing {name}")
    try:
        manuscript = (path / "manuscript.md").read_text(encoding="utf-8")
        tokens = re.findall(r"\[CLAIM:([^\]\n]*)\]", manuscript)
        if manuscript.count("[CLAIM:") != len(tokens):
            errors.append("Malformed manuscript claim token")
        for cid in tokens:
            if cid not in tables["claims"]:
                errors.append(f"Manuscript: unknown claim {cid}")
            elif release and tables["claims"][cid]["status"] != "approved":
                errors.append(f"Manuscript: unapproved claim {cid}")
        if release and (not tokens or "[EVIDENCE NEEDED]" in manuscript):
            errors.append("Release requires claim links and no evidence placeholders")
        if release:
            protocol = (path / "protocol.md").read_text(encoding="utf-8")
            if "Status: DRAFT" in protocol or "TODO" in protocol:
                errors.append("Release requires completed, human-approved protocol")
    except (OSError, UnicodeError) as exc:
        errors.append(str(exc))
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    start = sub.add_parser("init")
    start.add_argument("path")
    start.add_argument("--mode", choices=MODES, default="literature")
    check = sub.add_parser("validate")
    check.add_argument("path")
    check.add_argument("--release", action="store_true")
    args = parser.parse_args()
    if args.action == "init":
        try:
            init_project(args.path, args.mode)
        except (OSError, ValueError) as exc:
            print(f"Initialisation failed: {exc}", file=sys.stderr)
            return 1
        print("Initialised. Human protocol approval is required.")
        return 0
    errors = validate(args.path, args.release)
    for error in errors:
        print(error, file=sys.stderr)
    print(f"{len(errors)} structural error(s). Scientific truth and human approval are not independently verified.")
    return int(bool(errors))

if __name__ == "__main__":
    sys.exit(main())
