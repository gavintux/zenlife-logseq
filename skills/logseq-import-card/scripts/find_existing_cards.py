#!/usr/bin/env python3
"""Index and search existing business card pages in a Logseq Graph.

Used by logseq-import-card to detect duplicate contacts and trigger
"re-meeting / card refresh" updates instead of creating duplicate pages.
Supports Logseq native `key:: value` page properties (kebab-case & snake_case)
and namespace-encoded filenames (`pages/02領域___人脈名片___<Name>.md`).
Pure Python stdlib (no third-party dependencies).
"""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import Any

LIST_KEYS = {
    "categories",
    "type",
    "met-dates",
    "met_dates",
    "alias",
    "aliases",
    "org",
    "loc",
    "topics",
    "introduced-by",
    "introduced_by",
    "related",
    "tags",
}


def normalize_digits(value: str) -> str:
    return re.sub(r"\D+", "", value or "")


def strip_wikilink(value: str) -> str:
    s = value.strip().strip('"').strip("'")
    if s.startswith("[[") and s.endswith("]]"):
        inner = s[2:-2]
        return inner.split("|", 1)[0].strip()
    if s.startswith("#[[") and s.endswith("]]"):
        return s[3:-2].strip()
    if s.startswith("#"):
        return s[1:].strip()
    return s


def split_logseq_list(raw: str) -> list[str]:
    """Split a Logseq comma-separated property value while respecting [[...]] links."""
    parts: list[str] = []
    buf: list[str] = []
    bracket_depth = 0
    for ch in raw:
        if ch == "[":
            bracket_depth += 1
            buf.append(ch)
        elif ch == "]":
            bracket_depth = max(0, bracket_depth - 1)
            buf.append(ch)
        elif ch == "," and bracket_depth == 0:
            item = "".join(buf).strip()
            if item:
                parts.append(item)
            buf = []
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def parse_logseq_properties(text: str) -> dict[str, Any]:
    """Parse Logseq top-of-page `key:: value` properties (also tolerates YAML frontmatter)."""
    lines = text.splitlines()
    data: dict[str, Any] = {}

    for line in lines:
        stripped = line.strip()
        if not stripped:
            if data:
                break
            continue
        m = re.match(r"^([A-Za-z0-9_\-\u4e00-\u9fff]+)::\s*(.*)$", stripped)
        if not m:
            break
        key = m.group(1).strip().lower()
        val = m.group(2).strip()
        if key in LIST_KEYS:
            data[key] = split_logseq_list(val) if val else []
        else:
            data[key] = val

    return data


def as_list(val: Any) -> list[str]:
    if isinstance(val, list):
        return [str(x).strip() for x in val if str(x).strip()]
    if isinstance(val, str) and val.strip():
        return split_logseq_list(val)
    return []


def get_prop(props: dict[str, Any], *keys: str) -> Any:
    for k in keys:
        if k in props and props[k] not in ("", [], None):
            return props[k]
    return ""


def index_cards(pages_dir: Path, namespace_prefix: str) -> list[dict[str, Any]]:
    if not pages_dir.is_dir():
        return []

    prefix = f"{namespace_prefix}___" if namespace_prefix else ""
    pattern = f"{prefix}*.md" if prefix else "*.md"
    records: list[dict[str, Any]] = []

    for md in sorted(pages_dir.glob(pattern)):
        stem = md.stem
        display_name = stem[len(prefix) :] if prefix and stem.startswith(prefix) else stem
        if display_name.startswith("00") or "Template" in display_name:
            continue
        try:
            content = md.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        props = parse_logseq_properties(content)
        records.append(
            {
                "path": str(md.resolve()),
                "filename": md.name,
                "page_name": stem.replace("___", "/"),
                "name": display_name,
                "aliases": as_list(get_prop(props, "alias", "aliases")),
                "type": [strip_wikilink(x) for x in as_list(props.get("type"))],
                "org": [strip_wikilink(x) for x in as_list(props.get("org"))],
                "department": str(props.get("department") or ""),
                "job_title": str(get_prop(props, "job-title", "job_title", "title") or ""),
                "mobile": str(props.get("mobile") or ""),
                "phone": str(props.get("phone") or ""),
                "email": str(props.get("email") or ""),
                "line_id": str(get_prop(props, "line-id", "line_id") or ""),
                "first_met": strip_wikilink(str(get_prop(props, "first-met", "first_met") or "")),
                "last": strip_wikilink(str(props.get("last") or "")),
                "met_dates": [strip_wikilink(x) for x in as_list(get_prop(props, "met-dates", "met_dates"))],
                "description": str(props.get("description") or ""),
            }
        )
    return records


def match_record(
    rec: dict[str, Any],
    name: str,
    mobile: str,
    phone: str,
    email: str,
    line_id: str,
    org: str,
) -> list[str]:
    reasons: list[str] = []

    if name:
        q = name.strip().lower()
        candidates = [rec["name"].lower()] + [a.lower() for a in rec["aliases"]]
        base_name = re.sub(r"\s*[\(（].*?[\)）]\s*$", "", rec["name"]).strip().lower()
        candidates.append(base_name)
        if q in candidates:
            reasons.append("exact_name_or_alias")
        elif any(q in c or c in q for c in candidates if len(c) >= 2):
            reasons.append("partial_name")

    q_mob = normalize_digits(mobile)
    if q_mob and len(q_mob) >= 7:
        if q_mob == normalize_digits(rec["mobile"]) or q_mob == normalize_digits(rec["phone"]):
            reasons.append("mobile_match")

    q_phone = normalize_digits(phone)
    if q_phone and len(q_phone) >= 7:
        if q_phone == normalize_digits(rec["phone"]) or q_phone == normalize_digits(rec["mobile"]):
            reasons.append("phone_match")

    if email and rec["email"] and email.strip().lower() == rec["email"].strip().lower():
        reasons.append("email_match")

    if line_id and rec["line_id"] and line_id.strip().lower() == rec["line_id"].strip().lower():
        reasons.append("line_id_match")

    if org and rec["org"]:
        q_org = strip_wikilink(org).lower()
        if any(q_org in o.lower() or o.lower() in q_org for o in rec["org"] if o):
            reasons.append("org_match")

    return reasons


def main() -> int:
    parser = argparse.ArgumentParser(description="Search or list existing Logseq business cards.")
    parser.add_argument("--graph", "--vault", dest="graph", required=True, help="Path to Logseq graph.")
    parser.add_argument(
        "--namespace",
        default="02領域___人脈名片",
        help="Namespace filename prefix inside pages/ (default: 02領域___人脈名片).",
    )
    parser.add_argument("--name", default="", help="Contact name or alias to check.")
    parser.add_argument("--mobile", default="", help="Mobile number to check.")
    parser.add_argument("--phone", default="", help="Landline phone to check.")
    parser.add_argument("--email", default="", help="Email address to check.")
    parser.add_argument("--line-id", default="", help="LINE ID to check.")
    parser.add_argument("--org", default="", help="Organization name to check.")
    args = parser.parse_args()

    graph = Path(os.path.expanduser(args.graph)).resolve()
    pages_dir = graph / "pages"
    records = index_cards(pages_dir, args.namespace)

    has_query = any([args.name, args.mobile, args.phone, args.email, args.line_id, args.org])
    if has_query:
        matches = []
        for rec in records:
            reasons = match_record(rec, args.name, args.mobile, args.phone, args.email, args.line_id, args.org)
            if reasons:
                item = dict(rec)
                item["match_reasons"] = reasons
                matches.append(item)
        output = {
            "pages_dir": str(pages_dir),
            "namespace": args.namespace.replace("___", "/"),
            "total_existing": len(records),
            "matches": matches,
        }
    else:
        output = {
            "pages_dir": str(pages_dir),
            "namespace": args.namespace.replace("___", "/"),
            "total_existing": len(records),
            "cards": records,
        }

    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
