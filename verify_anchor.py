#!/usr/bin/env python3
"""
Public Commit-Reveal Verifier for Central Plus-Minus (CPM) Pre-Tip Audit Logs.

Usage:
  python verify_anchor.py path/to/pretip_audit_log.jsonl
"""
import hashlib, json, os, sys

def verify(log_path, anchors_path="anchors.jsonl"):
    if not os.path.exists(log_path):
        print(f"ERROR: audit log not found: {log_path}")
        return 1
    if not os.path.exists(anchors_path):
        print(f"ERROR: anchors file not found: {anchors_path}")
        return 1

    raw_lines = [ln for ln in open(log_path, "rb").readlines() if ln.strip()]
    prev_hash = "0" * 64
    prefix_tail = {}
    prefix_file = {}
    buf = b""

    for idx, raw in enumerate(raw_lines, 1):
        buf += raw
        entry = json.loads(raw.decode("utf-8"))
        claimed_prev = entry.get("prev_sha256")
        claimed_sha = entry.get("sha256")
        if claimed_prev != prev_hash:
            print(f"FAIL at line {idx}: prev_sha256 mismatch ({claimed_prev} != {prev_hash})")
            return 1
        rec = {k: v for k, v in entry.items() if k not in ("prev_sha256", "sha256")}
        payload = json.dumps(rec, sort_keys=True, separators=(",", ":"))
        expected = hashlib.sha256((prev_hash + "|" + payload).encode("utf-8")).hexdigest()
        if claimed_sha != expected:
            print(f"FAIL at line {idx}: sha256 mismatch ({claimed_sha} != {expected})")
            return 1
        prev_hash = claimed_sha
        prefix_tail[idx] = claimed_sha
        prefix_file[idx] = hashlib.sha256(buf).hexdigest()

    print(f"PASS: Internal hash chain verified ({len(raw_lines)} entries, tail={prev_hash[:16]}...).")

    anchors = [json.loads(ln) for ln in open(anchors_path, "r", encoding="utf-8") if ln.strip()]
    if not anchors:
        print("INFO: anchors.jsonl has 0 published anchors yet.")
        return 0

    matched = 0
    for a in anchors:
        n = int(a["audit_entries_count"])
        if n not in prefix_tail:
            print(f"FAIL: anchor expects {n} entries ({a['date_et']}), log only has {len(raw_lines)}")
            return 1
        if prefix_tail[n] != a["audit_log_tail_sha256"]:
            print(f"FAIL: tail hash mismatch at count={n} ({a['date_et']})")
            return 1
        if prefix_file[n] != a["audit_log_file_sha256"]:
            print(f"FAIL: file hash mismatch at count={n} ({a['date_et']})")
            return 1
        matched += 1

    print(f"PASS: All {matched}/{len(anchors)} public GitHub pre-tip anchors matched exact log prefixes.")
    return 0

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python verify_anchor.py path/to/pretip_audit_log.jsonl")
        sys.exit(2)
    sys.exit(verify(sys.argv[1], os.path.join(os.path.dirname(os.path.abspath(__file__)), "anchors.jsonl")))
