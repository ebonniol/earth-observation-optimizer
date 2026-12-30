# Phase 1 handoff · review required

**Decision requested from Eloy:** review the evidence and decide whether to close Phase 1 including the completed NOAA-21 pilot. No automatic transition. Nothing staged, committed, pushed or deployed.

## Review packet

Share phase1_implementation_report.md, phase1_data_audit.md, phase1_validation_report.md, phase1_user_guide.md and this phase1_handoff.md from outputs/reports. Keep data/raw, data/manifests/local, private screenshots and all credentials local. The two synthetic screenshots are under outputs/figures.

Review DECISIONS.md against PROJECT_SPEC.md, then the two config CSVs, docs/methodology, the manifest hashes and LIMITATIONS.md. Inspect cached and static globes separately. The latest pointers are machine-local. A fresh checkout starts with the synthetic path until acquisition.

## Open dependencies

- The key was used transiently. Review the NOAA-21 substitution and local-only evidence in outputs/figures/local-firms.png. The original NOAA-20 response was rejected and was not retried.
- Historical GP request needs owner action. No forms or email sent. Current records must never be presented as contemporaneous with January 2025 events. The three historical STAC items were from Sentinel-2A, outside the current reference list.
- Confirm redistribution separately for each provider and derivative before sharing real data. Recheck CDSE endpoint and service limits before another metadata pull.
- Review the provisional 24 h warning, ±72 h range, preview interpolation and catalog status evidence. The display cannot establish operational capability. No physical validation or ground truth yet.

## Inputs for a separately authorized Phase 2

A later reviewer will need matched epoch reference cases, documented time and coordinate conventions, independently validated transformations and geospatial edge cases. Resolve acceptable error tolerances and date-specific status evidence before relying on propagation. Retain separate acquisition, publication and hypothetical decision times. This document records needs only.

## Git review

Run git status --short --untracked-files=all, git diff -- README.md, git diff --check, git status --ignored --short and git ls-files. Untracked files do not appear in ordinary diffs. After explicit approval only, stage reviewed paths individually. Inspect git diff --cached --name-status, git diff --cached --check and git diff --cached. Exclude supplied planning documents unless approved for sharing. Commit only after content approval. Push to the existing origin/main only with publication approval. Do not force-add ignored artifacts.
