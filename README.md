# Central Plus-Minus (`CPM`) — Public Pre-Tip Cryptographic Audit Anchor

This repository serves as a **public, immutable commit–reveal timestamp log** for out-of-sample forward validation of **Central Plus-Minus (`CPM`)** NBA game projections.

## How Commit–Reveal Verification Works

1. **Before Tip-Off (Commit):** Prior to each NBA game's tip-off, the automated forecasting pipeline locks every scheduled game's pre-tip projection (blind spread, hybrid spread, win probability, volatility `σ`, market spread at lock, and any triggered plays) into a local SHA-256 hash-chained log (`pretip_audit_log.jsonl`). Immediately after locking, the pipeline appends **only the cryptographic SHA-256 digest** of that log to `anchors.jsonl` and pushes a timestamped commit to this public repository. No picks, teams, or spreads are exposed before tip-off.
2. **After Games Complete (Reveal):** When a validation window closes and the research paper or public proof table is published, the full `pretip_audit_log.jsonl` is released alongside final game results and closing lines.
3. **Independent Public Audit (Verify):** Anyone can verify that **zero** projections were altered, deleted, or backfitted after tip-off by running:
   ```bash
   python verify_anchor.py path/to/pretip_audit_log.jsonl
   ```
   The verifier checks:
   - Every line's internal SHA-256 hash chain (`prev_sha256 | canonical_json == sha256`), and
   - That each historical prefix hash matches the exact GitHub-timestamped commit digest recorded in `anchors.jsonl` **prior to tip-off**.

## Anchor Record Schema (`anchors.jsonl`)

Each line in `anchors.jsonl` records:
- `date_et`: NBA slate date (US Eastern)
- `anchored_at_utc`: UTC timestamp when the anchor was generated
- `new_entries_this_lock`: Number of new pre-tip game/pick locks added in this run
- `audit_entries_count`: Cumulative entries in `pretip_audit_log.jsonl` at anchor time
- `audit_log_tail_sha256`: Chained SHA-256 of the final entry in `pretip_audit_log.jsonl`
- `audit_log_file_sha256`: Whole-file SHA-256 of `pretip_audit_log.jsonl` at anchor time
- `earliest_new_tip_utc`: Earliest tip-off timestamp among newly locked games (proving `anchored_at_utc < earliest_new_tip_utc`)
