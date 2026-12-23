#!/usr/bin/env python3
"""Search existing Contact pages in a Logseq 2.0.4 DB Graph via official `logseq` CLI.

Queries `logseq list node --tags Contact -o json` and matches by page title,
mobile, phone, email, line-id, or org to prevent duplicate contacts and trigger
"re-meeting / card refresh" updates.
Pure Python stdlib — zero third-party dependencies.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def find_logseq_bin() -> str:
    found = shutil.which("logseq")
    if found:
        return found
    cand = Path.home() / ".local" / "bin" / "logseq"
    if cand.is_file():
        return str(cand)
    raise RuntimeError("找不到 `logseq` CLI，請確認已安裝 Logseq 2.0.4。")


def run_logseq_json(logseq_bin: str, args: list[str], root_dir: str = "") -> Any:
    cmd = [logseq_bin]
    if root_dir:
        cmd.extend(["--root-dir", root_dir])
    cmd.extend([*args, "-o", "json"])
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    stdout = proc.stdout.strip()
    if proc.returncode != 0:
        raise RuntimeError(f"logseq CLI failed ({proc.returncode}): {stdout or proc.stderr.strip()}")
    if not stdout:
        return {}
    try:
        return json.loads(stdout)
    except json.JSONDecodeError:
        for line in reversed(stdout.splitlines()):
            s = line.strip()
            if s.startswith(("{", "[")):
                try:
                    return json.loads(s)
                except json.JSONDecodeError:
                    pass
        return {}


def normalize_digits(value: str) -> str:
    return re.sub(r"\D+", "", value or "")


def extract_records(payload: Any) -> list[dict[str, Any]]:
    """Normalize `logseq list node --tags Contact -o json` response across CLI versions."""
    raw_items: list[Any] = []
    if isinstance(payload, list):
        raw_items = payload
    elif isinstance(payload, dict):
        for key in ("data", "nodes", "items", "result", "results"):
            val = payload.get(key)
            if isinstance(val, list):
                raw_items = val
                break
            if isinstance(val, dict):
                for sub_key in ("nodes", "items", "rows"):
                    if isinstance(val.get(sub_key), list):
                        raw_items = val[sub_key]
                        break
                if raw_items:
                    break

    records: list[dict[str, Any]] = []
    for item in raw_items:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or item.get("name") or item.get("block/title") or "").strip()
        props = item.get("properties") if isinstance(item.get("properties"), dict) else {}
        # Flatten any property keys by suffix
        flat: dict[str, Any] = {}
        for k, v in {**item, **props}.items():
            short = str(k).split("/")[-1].lower()
            flat[short] = v

        display_name = title.split("/")[-1] if "/" in title else title
        records.append(
            {
                "id": item.get("id") or item.get("db/id"),
                "uuid": item.get("uuid") or item.get("block/uuid") or "",
                "page_name": title,
                "name": display_name,
                "mobile": str(flat.get("mobile") or ""),
                "phone": str(flat.get("phone") or ""),
                "email": str(flat.get("email") or ""),
                "line_id": str(flat.get("line-id") or flat.get("line_id") or ""),
                "org": flat.get("org") if isinstance(flat.get("org"), list) else ([str(flat["org"])] if flat.get("org") else []),
                "job_title": str(flat.get("job-title") or flat.get("job_title") or ""),
                "raw_text": json.dumps(item, ensure_ascii=False),
            }
        )
    return records


def match_record(rec: dict[str, Any], name: str, mobile: str, phone: str, email: str, line_id: str, org: str) -> list[str]:
    reasons: list[str] = []
    raw_lower = rec["raw_text"].lower()

    if name:
        q = name.strip().lower()
        base_name = re.sub(r"\s*[\(（].*?[\)）]\s*$", "", rec["name"]).strip().lower()
        if q in (rec["name"].lower(), base_name, rec["page_name"].lower()):
            reasons.append("exact_name")
        elif len(q) >= 2 and (q in rec["name"].lower() or q in raw_lower):
            reasons.append("partial_name_or_alias")

    q_mob = normalize_digits(mobile)
    if q_mob and len(q_mob) >= 7:
        if q_mob in normalize_digits(rec["mobile"]) or q_mob in normalize_digits(rec["phone"]) or q_mob in normalize_digits(rec["raw_text"]):
            reasons.append("mobile_match")

    q_phone = normalize_digits(phone)
    if q_phone and len(q_phone) >= 7:
        if q_phone in normalize_digits(rec["phone"]) or q_phone in normalize_digits(rec["raw_text"]):
            reasons.append("phone_match")

    if email and email.strip().lower() in raw_lower:
        reasons.append("email_match")

    if line_id and line_id.strip().lower() in raw_lower:
        reasons.append("line_id_match")

    if org and org.strip().lower() in raw_lower:
        reasons.append("org_match")

    return reasons


def main() -> int:
    parser = argparse.ArgumentParser(description="Search existing Contact pages in Logseq 2.0.4 DB Graph.")
    parser.add_argument(
        "--graph",
        "-g",
        default=os.getenv("LOGSEQ_GRAPH", ""),
        required=not os.getenv("LOGSEQ_GRAPH"),
        help="Logseq 2.0.4 DB Graph name (or LOGSEQ_GRAPH env var).",
    )
    parser.add_argument("--root-dir", default=os.getenv("LOGSEQ_CLI_ROOT_DIR", ""), help="Optional Logseq CLI root dir.")
    parser.add_argument("--tag", default="Contact", help="Contact schema tag name (default: Contact).")
    parser.add_argument("--name", default="", help="Contact name or alias to check.")
    parser.add_argument("--mobile", default="", help="Mobile number to check.")
    parser.add_argument("--phone", default="", help="Landline phone to check.")
    parser.add_argument("--email", default="", help="Email address to check.")
    parser.add_argument("--line-id", default="", help="LINE ID to check.")
    parser.add_argument("--org", default="", help="Organization name to check.")
    args = parser.parse_args()

    logseq_bin = find_logseq_bin()
    try:
        payload = run_logseq_json(
            logseq_bin,
            ["list", "node", "--graph", args.graph, "--tags", args.tag],
            root_dir=args.root_dir,
        )
    except RuntimeError as exc:
        # Tag might not exist yet on a fresh graph
        print(json.dumps({"graph": args.graph, "tag": args.tag, "total_existing": 0, "matches": [], "note": str(exc)}, ensure_ascii=False, indent=2))
        return 0

    records = extract_records(payload)
    has_query = any([args.name, args.mobile, args.phone, args.email, args.line_id, args.org])

    if has_query:
        matches = []
        for rec in records:
            reasons = match_record(rec, args.name, args.mobile, args.phone, args.email, args.line_id, args.org)
            if reasons:
                cleaned = {k: v for k, v in rec.items() if k != "raw_text"}
                cleaned["match_reasons"] = reasons
                matches.append(cleaned)
        out = {"graph": args.graph, "tag": args.tag, "total_existing": len(records), "matches": matches}
    else:
        cleaned_all = [{k: v for k, v in rec.items() if k != "raw_text"} for rec in records]
        out = {"graph": args.graph, "tag": args.tag, "total_existing": len(records), "cards": cleaned_all}

    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
