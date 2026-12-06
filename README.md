# ResearchLedger

An auditable framework for AI-assisted scientific research.

**Version 0.2.0 — experimental foundation.** ResearchLedger is a local-first, model-independent collection of research templates and integrity checks. It makes the path from source or observation to scientific claim explicit. A passing validator checks bookkeeping, not truth.

## Quick start

Requires Python 3.10+; no external Python dependencies.

```sh
git clone https://github.com/arthuc01/ResearchLedger.git
cd ResearchLedger
python researchledger.py init my-project --mode computational
python researchledger.py validate my-project
python -m unittest discover -s tests -v
```

Choose `literature`, `computational`, or `experimental` for the project mode. Initialise into a new path, commit the protocol, and use your preferred agent in the generated workspace. The copied AGENTS.md is the operating contract. Claude Code users also receive CLAUDE.md. All three modes share the same basic ledgers; mode-specific scientific requirements are documented in protocol.md.

## Workflow

1. Human defines research question, scope, eligibility, acceptance criteria and applicable policies in protocol.md.
2. Record searches, screen sources and collect primary evidence with exact locators. Record unavailable full texts rather than guessing.
3. Register claims, hypotheses, contradictions and negative findings; distinguish observations from interpretation.
4. Human independently checks primary evidence and approves specific evidence and claims. Agent checks are not human approval.
5. Draft only from approved claims; link statements with inline tokens such as [CLAIM:C001]. Mark missing support [EVIDENCE NEEDED].
6. Run validation and independent review using prompts/independent_review.md in a fresh session. Resolve review findings and obtain human sign-off.
7. Run `python researchledger.py validate my-project --release` from the ResearchLedger checkout before preparing a manuscript for submission. It requires a nonempty set of cited, human-approved claims, no unresolved placeholder, and no open contradiction/review item. It is a conservative bookkeeping gate, not a publication decision. Strip claim tokens only from a derived submission copy; retain the audited manuscript.

See [data dictionary](docs/DATA_DICTIONARY.md), [scientific workflow](docs/WORKFLOW.md), [roadmap](ROADMAP.md), and [education project proposal](education/RESEARCH_PROPOSAL.md).

## Human approval and change detection

After independently inspecting an evidence row, the human reviewer runs:

```sh
python researchledger.py digest my-project E001
```

Copy the printed digest into `verified_digest`, enter your own name and date, and set status to verified. Repeat for a claim using its C identifier and `approved_digest`, only after reviewing the linked evidence and claim wording. The command never writes approvals. Editing evidence content invalidates its previous verification and all dependent claim digests; editing a claim invalidates its approval. Re-review and explicitly record the new approval. Agents must not perform this step on behalf of humans. Digests detect ordinary changes, not deliberate forgery, and do not hash the original source file.

Existing v0.1 projects: append the new digest columns to the two CSV headers and add empty cells to each row; reset verified/approved records to pending and re-review. Back up before migration. New projects already have the columns.

Try the [synthetic mass spectrometry example](examples/mass_spectrometry/README.md).

## Limitations and responsible use

Never upload confidential, identifiable, unpublished or licensed material to an AI system or public repository without authorisation. Keep sensitive data locally in approved storage; store non-sensitive identifiers and provenance in the ledger. Git is not a secure deletion mechanism. Check institutional assessment and journal policies before using AI. Human authors retain accountability. Do not infer correctness from a clean validation report or from agreement between models.

Inspired by Green et al., *Scalp–ear–nipple syndrome: a clinical and pathogenetic review using novel artificial intelligence methodology*, British Journal of Dermatology (2026), [article](https://academic.oup.com/bjd/article/195/6/910/8846247), and wider reproducible research practices. This independent project is not affiliated with the authors or journal.

Licence: [MIT](LICENSE) for original software, documentation and templates. Third-party papers, data and other material retain their own rights.
