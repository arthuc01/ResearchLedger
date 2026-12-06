# Synthetic mass spectrometry case study

This is fictional, not a real metabolite identification. From the repository root:

```sh
python examples/mass_spectrometry/build_example.py demo-ms
python researchledger.py validate demo-ms
python researchledger.py validate demo-ms --release
```

Ordinary validation should pass; release must fail because no human has approved the protocol or claims. The example separates calculated mass error, mass-consistent interpretation and unsupported unique structural assignment. A human should review the calculation before approval. Exercise: approve a defensible claim using the main README, then alter the evidence summary. Validation should reject stale verification and dependent approval.
