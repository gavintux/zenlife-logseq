#!/usr/bin/env python3
"""Create or update a Logseq business card page safely.

Strictly enforces unified Logseq Graph conventions:
- Top-of-page Logseq native `key:: value` properties (kebab-case, NO YAML `---`)
- `job-title::` instead of `title::` (so Logseq never overwrites page title)
- `alias::` for aliases, `[[YYYY-MM-DD]]` dates, comma-separated `[[wikilinks]]`
- Tab-indented Logseq Outliner blocks (`- ` / `\t- `)
- Card images archived to `assets/cards/YYYY-MM-DD_<name>_正.jpg` (& `_反.jpg`)
  and embedded as `![名片正面](../assets/cards/...)` inside a `collapsed:: true` block
- Never deletes desktop originals; optionally archives `00inbox/cards/` sources to
  `00inbox/_archive/cards/YYYY-MM-DD/`
- Supports both `create` (new contact) and `update` (re-meeting / card refresh)
  plus `--dry-run` preview mode.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from find_existing_cards import as_list, parse_logseq_properties, strip_wikilink  # noqa: E402

CONVERT_TO_JPG_EXTS = {".heic", ".heif", ".tif", ".tiff"}
ILLEGAL_FILENAME_CHARS = re.compile(r'[\\/:*?"<>|]+')

PROPERTY_KEY_ORDER = [
    "categories",
    "type",
    "created",
    "updated",
    "first-met",
    "last",
    "met-dates",
    "met-context",
    "alias",
    "org",
    "department",
    "job-title",
    "mobile",
    "phone",
    "email",
    "line-id",
    "website",
    "loc",
    "address",
    "topics",
    "introduced-by",
    "cover",
    "card-back",
    "description",
    "related",
    "tags",
]


def sanitize_filename(name: str) -> str:
    cleaned = ILLEGAL_FILENAME_CHARS.sub("_", name.strip())
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .")
    return cleaned or "未命名名片"


def ensure_wikilink(val: str) -> str:
    s = val.strip()
    if not s:
        return ""
    if s.startswith("[[") and s.endswith("]]"):
        return s
    return f"[[{s}]]"


def ensure_date_link(val: str) -> str:
    raw = strip_wikilink(str(val or "")).strip()
    if not raw:
        return ""
    return f"[[{raw}]]"


def ensure_tag(val: str) -> str:
    s = val.strip()
    if not s:
        return ""
    if s.startswith("#"):
        return s
    if " " in s:
        return f"#[[{s}]]"
    return f"#{s}"


def normalize_wikilink_list(values: Any) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for item in as_list(values):
        wl = ensure_wikilink(item)
        key = strip_wikilink(wl).lower()
        if wl and key not in seen:
            seen.add(key)
            result.append(wl)
    return result


def normalize_tag_list(values: Any) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for item in as_list(values):
        tg = ensure_tag(item)
        key = tg.lower()
        if tg and key not in seen:
            seen.add(key)
            result.append(tg)
    return result


def normalize_plain_list(values: Any) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for item in as_list(values):
        s = item.strip()
        if s and s.lower() not in seen:
            seen.add(s.lower())
            result.append(s)
    return result


def render_properties(props: dict[str, Any]) -> str:
    lines: list[str] = []
    written: set[str] = set()

    def fmt_line(key: str, val: Any) -> str:
        if isinstance(val, list):
            joined = ", ".join(str(x).strip() for x in val if str(x).strip())
            return f"{key}:: {joined}" if joined else f"{key}::"
        s = "" if val is None else str(val).strip()
        return f"{key}:: {s}" if s else f"{key}::"

    for key in PROPERTY_KEY_ORDER:
        if key in props:
            lines.append(fmt_line(key, props[key]))
            written.add(key)
    for key, val in props.items():
        if key not in written:
            lines.append(fmt_line(key, val))
    return "\n".join(lines)


def unique_attachment_path(attach_dir: Path, base_stem: str, ext: str) -> Path:
    cand = attach_dir / f"{base_stem}{ext}"
    idx = 2
    while cand.exists():
        cand = attach_dir / f"{base_stem}_{idx}{ext}"
        idx += 1
    return cand


def archive_card_image(
    src_path: Path,
    graph: Path,
    attach_rel: str,
    date_str: str,
    person_name: str,
    side_label: str,
    dry_run: bool,
) -> tuple[str, Path]:
    """Copy (or convert HEIC->JPG) card image into assets/cards/ and return (logseq_rel_path, dest_path)."""
    attach_dir = graph / attach_rel
    src_ext = src_path.suffix.lower()
    target_ext = ".jpg" if src_ext in CONVERT_TO_JPG_EXTS else src_ext
    safe_person = sanitize_filename(person_name)
    base_stem = f"{date_str}_{safe_person}_{side_label}"
    dest = unique_attachment_path(attach_dir, base_stem, target_ext)
    # Relative from pages/ to assets/cards/...
    rel_from_pages = f"../{attach_rel.strip('/')}/{dest.name}"

    if dry_run:
        return rel_from_pages, dest

    attach_dir.mkdir(parents=True, exist_ok=True)
    if src_ext in CONVERT_TO_JPG_EXTS and shutil.which("sips"):
        proc = subprocess.run(
            [
                "sips",
                "-s",
                "format",
                "jpeg",
                "-s",
                "formatOptions",
                "88",
                str(src_path),
                "--out",
                str(dest),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"Failed converting {src_path} to JPEG: {proc.stderr.strip()}")
    else:
        shutil.copy2(src_path, dest)

    return rel_from_pages, dest


def build_quick_contact_lines(props: dict[str, Any]) -> list[str]:
    org_parts = [strip_wikilink(x) for x in as_list(props.get("org"))]
    dept = str(props.get("department") or "").strip()
    job_title = str(props.get("job-title") or "").strip()
    role_bits = [p for p in [" / ".join(org_parts), dept, job_title] if p]

    mobile = str(props.get("mobile") or "").strip()
    phone = str(props.get("phone") or "").strip()
    email = str(props.get("email") or "").strip()
    line_id = str(props.get("line-id") or "").strip()
    address = str(props.get("address") or "").strip()
    website = str(props.get("website") or "").strip()

    mobile_disp = f"[{mobile}](tel:{re.sub(r'[^0-9+]', '', mobile)})" if mobile else ""
    email_disp = f"[{email}](mailto:{email})" if email else ""

    return [
        f"\t- **組織／職稱**：{' — '.join(role_bits)}" if role_bits else "\t- **組織／職稱**：",
        f"\t- **手機**：{mobile_disp}",
        f"\t- **市話**：{phone}",
        f"\t- **Email**：{email_disp}",
        f"\t- **LINE**：{line_id}",
        f"\t- **地址**：{address}",
        f"\t- **網站**：{website}",
    ]


def build_meeting_bullet(
    meeting_date: str,
    label: str,
    context: str,
    summary: str,
    followup: str,
    extra_notes: list[str] | None = None,
) -> str:
    date_link = ensure_date_link(meeting_date)
    lines = [f"\t- **{date_link}｜{label}**："]
    lines.append(f"\t\t- **場景**：{context}" if context else "\t\t- **場景**：")
    lines.append(f"\t\t- **互動重點**：{summary}" if summary else "\t\t- **互動重點**：")
    if extra_notes:
        for note in extra_notes:
            lines.append(f"\t\t- **異動紀錄**：{note}")
    lines.append(f"\t\t- **後續跟進**：{followup}" if followup else "\t\t- **後續跟進**：")
    return "\n".join(lines)


def build_new_page_markdown(
    person_name: str,
    props: dict[str, Any],
    meeting_summary: str,
    followup: str,
    remarks: list[str],
) -> str:
    parts = [render_properties(props), ""]

    # Collapsible card images block
    parts.append("- ## 名片原圖")
    parts.append("  collapsed:: true")
    has_img = False
    if props.get("cover"):
        parts.append(f"\t- ![{person_name} 名片正面]({props['cover']})")
        has_img = True
    if props.get("card-back"):
        parts.append(f"\t- ![{person_name} 名片反面]({props['card-back']})")
        has_img = True
    if not has_img:
        parts.append("\t- （尚未附上名片圖檔）")

    parts.append("- ## 快速聯絡")
    parts.extend(build_quick_contact_lines(props))

    parts.append("- ## 見面與互動紀錄")
    parts.append(
        build_meeting_bullet(
            meeting_date=str(props.get("first-met") or props.get("created") or ""),
            label="初次見面",
            context=str(props.get("met-context") or ""),
            summary=meeting_summary,
            followup=followup,
        )
    )

    parts.append("- ## 備註與記憶點")
    if remarks:
        for r in remarks:
            parts.append(f"\t- {r}")
    else:
        parts.append("\t- ")

    parts.append("- ## 相關會議")
    parts.append(f"\t- {{{{query (and (page-property :categories [[Meetings]]) [[{person_name}]])}}}}")
    parts.append("")
    return "\n".join(parts)


def split_properties_and_body(text: str) -> tuple[dict[str, Any], str]:
    props = parse_logseq_properties(text)
    lines = text.splitlines()
    body_start = 0
    seen_prop = False
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            if seen_prop:
                body_start = i + 1
                break
            body_start = i + 1
            continue
        if re.match(r"^[A-Za-z0-9_\-\u4e00-\u9fff]+::", stripped):
            seen_prop = True
            body_start = i + 1
        else:
            body_start = i
            break
    body = "\n".join(lines[body_start:]).lstrip("\n")
    return props, body


def append_under_outliner_heading(body: str, heading: str, block: str) -> str:
    """Append a tab-indented outliner block under `- ## <heading>` before the next `- ## `."""
    pattern = re.compile(rf"(^-\s+##\s+{re.escape(heading)}\s*$)", re.MULTILINE)
    m = pattern.search(body)
    if not m:
        return body.rstrip() + f"\n- ## {heading}\n{block}\n"

    after_start = m.end()
    next_h = re.search(r"^-\s+##\s+", body[after_start:], re.MULTILINE)
    if next_h:
        insert_pos = after_start + next_h.start()
        prefix = body[:insert_pos].rstrip()
        suffix = body[insert_pos:].lstrip("\n")
        return f"{prefix}\n{block}\n{suffix}"
    return body.rstrip() + f"\n{block}\n"


def refresh_quick_contact_section(body: str, props: dict[str, Any]) -> str:
    pattern = re.compile(r"(^-\s+##\s+快速聯絡\s*$\n)(.*?)(?=^-\s+##\s+|\Z)", re.MULTILINE | re.DOTALL)
    new_lines = "\n".join(build_quick_contact_lines(props)) + "\n"
    if pattern.search(body):
        return pattern.sub(rf"\g<1>{new_lines}", body, count=1)
    return body


def prepend_image_in_block(body: str, person_name: str, image_items: list[tuple[str, str]]) -> str:
    if not image_items:
        return body
    embed_lines = "\n".join(f"\t- ![{person_name} 名片{side}]({rel})" for side, rel in image_items)
    pattern = re.compile(r"(^-\s+##\s+名片原圖\s*$(?:\n\s+collapsed::\s*\S+\s*$)?)", re.MULTILINE)
    m = pattern.search(body)
    if m:
        pos = m.end()
        return body[:pos] + "\n" + embed_lines + body[pos:]
    return f"- ## 名片原圖\n  collapsed:: true\n{embed_lines}\n{body}"


def archive_inbox_files(inbox_files: list[str], graph: Path, today: str, dry_run: bool) -> list[dict[str, str]]:
    moved: list[dict[str, str]] = []
    inbox_root = (graph / "00inbox" / "cards").resolve()
    archive_dir = graph / "00inbox" / "_archive" / "cards" / today

    for raw in inbox_files:
        src = Path(os.path.expanduser(raw)).resolve()
        if not src.exists():
            continue
        try:
            src.relative_to(inbox_root)
        except ValueError:
            continue

        dest = archive_dir / src.name
        idx = 2
        while dest.exists():
            dest = archive_dir / f"{src.stem}_{idx}{src.suffix}"
            idx += 1
        if not dry_run:
            archive_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))
        moved.append({"from": str(src), "to": str(dest)})
    return moved


def main() -> int:
    parser = argparse.ArgumentParser(description="Create or update a Logseq business card page.")
    parser.add_argument("--graph", "--vault", dest="graph", required=True, help="Path to Logseq graph.")
    parser.add_argument("--mode", choices=["create", "update"], required=True, help="create or update.")
    parser.add_argument("--data", required=True, help="Path to JSON payload file (or '-' for stdin).")
    parser.add_argument("--target", default="", help="Existing page path (required for --mode update).")
    parser.add_argument("--namespace", default="02領域___人脈名片", help="Namespace filename prefix inside pages/.")
    parser.add_argument("--attach-dir", default="assets/cards", help="Relative card attachment folder.")
    parser.add_argument("--archive-inbox", action="store_true", help="Archive processed 00inbox/cards/ files.")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing files.")
    parser.add_argument("--force", action="store_true", help="Allow overwrite in create mode.")
    args = parser.parse_args()

    graph = Path(os.path.expanduser(args.graph)).resolve()
    raw_json = sys.stdin.read() if args.data == "-" else Path(args.data).read_text(encoding="utf-8")
    payload: dict[str, Any] = json.loads(raw_json)

    today = dt.date.today().isoformat()
    person_name = str(payload.get("name") or "").strip()
    if not person_name:
        print(json.dumps({"error": "JSON payload must include non-empty 'name'."}, ensure_ascii=False))
        return 2

    meeting_date = strip_wikilink(str(payload.get("meeting_date") or payload.get("first_met") or today)).strip()
    job_title_input = str(payload.get("job_title") or payload.get("title") or "").strip()

    prefix = f"{args.namespace}___" if args.namespace else ""

    if args.mode == "create":
        filename_stem = sanitize_filename(str(payload.get("filename") or person_name))
        target_path = graph / "pages" / f"{prefix}{filename_stem}.md"
        if target_path.exists() and not args.force:
            print(
                json.dumps(
                    {
                        "error": f"Target page already exists: {target_path}",
                        "hint": "Use --mode update for an existing contact, or provide a distinct 'filename' (e.g. '王小明 (OO公司)').",
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 3
    else:
        if not args.target:
            print(json.dumps({"error": "--target is required for --mode update."}, ensure_ascii=False))
            return 2
        target_path = Path(os.path.expanduser(args.target)).resolve()
        if not target_path.is_file():
            print(json.dumps({"error": f"Target page not found: {target_path}"}, ensure_ascii=False))
            return 2

    front_src = str(payload.get("front_image") or "").strip()
    back_src = str(payload.get("back_image") or "").strip()

    archived_images: dict[str, str] = {}
    if front_src:
        rel, _ = archive_card_image(
            Path(os.path.expanduser(front_src)).resolve(),
            graph,
            args.attach_dir,
            meeting_date,
            person_name,
            "正",
            args.dry_run,
        )
        archived_images["front"] = rel
    if back_src:
        rel, _ = archive_card_image(
            Path(os.path.expanduser(back_src)).resolve(),
            graph,
            args.attach_dir,
            meeting_date,
            person_name,
            "反",
            args.dry_run,
        )
        archived_images["back"] = rel

    if args.mode == "create":
        created_date = strip_wikilink(str(payload.get("created") or today)).strip()
        first_met = strip_wikilink(str(payload.get("first_met") or meeting_date)).strip()
        raw_met_dates = sorted(
            {strip_wikilink(d) for d in normalize_plain_list(payload.get("met_dates")) + [first_met] if strip_wikilink(d)}
        )
        met_dates = [ensure_date_link(d) for d in raw_met_dates]
        last_met = strip_wikilink(str(payload.get("last") or raw_met_dates[-1])).strip()

        tags = normalize_tag_list(["contact"] + as_list(payload.get("tags")))

        props: dict[str, Any] = {
            "categories": ["[[People]]"],
            "type": normalize_wikilink_list(payload.get("type")),
            "created": ensure_date_link(created_date),
            "updated": ensure_date_link(today),
            "first-met": ensure_date_link(first_met),
            "last": ensure_date_link(last_met),
            "met-dates": met_dates,
            "met-context": str(payload.get("met_context") or "").strip(),
            "alias": normalize_plain_list(payload.get("aliases") or payload.get("alias")),
            "org": normalize_wikilink_list(payload.get("org")),
            "department": str(payload.get("department") or "").strip(),
            "job-title": job_title_input,
            "mobile": str(payload.get("mobile") or "").strip(),
            "phone": str(payload.get("phone") or "").strip(),
            "email": str(payload.get("email") or "").strip(),
            "line-id": str(payload.get("line_id") or "").strip(),
            "website": str(payload.get("website") or "").strip(),
            "loc": normalize_wikilink_list(payload.get("loc")),
            "address": str(payload.get("address") or "").strip(),
            "topics": normalize_wikilink_list(payload.get("topics")),
            "introduced-by": normalize_wikilink_list(payload.get("introduced_by")),
            "cover": archived_images.get("front", ""),
            "card-back": archived_images.get("back", ""),
            "description": str(payload.get("description") or "").strip(),
            "related": normalize_wikilink_list(payload.get("related")),
            "tags": tags,
        }

        md_text = build_new_page_markdown(
            person_name=person_name,
            props=props,
            meeting_summary=str(payload.get("meeting_summary") or "").strip(),
            followup=str(payload.get("followup") or "").strip(),
            remarks=normalize_plain_list(payload.get("remarks")),
        )

        if not args.dry_run:
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.write_text(md_text, encoding="utf-8")

        archived_inbox = []
        if args.archive_inbox:
            archived_inbox = archive_inbox_files(
                as_list(payload.get("inbox_source_files")), graph, today, args.dry_run
            )

        print(
            json.dumps(
                {
                    "status": "dry_run" if args.dry_run else "created",
                    "target_path": str(target_path),
                    "page_name": target_path.stem.replace("___", "/"),
                    "archived_images": archived_images,
                    "archived_inbox": archived_inbox,
                    "markdown": md_text if args.dry_run else None,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    # --- UPDATE MODE (re-meeting / card refresh) ---
    existing_text = target_path.read_text(encoding="utf-8")
    props, body = split_properties_and_body(existing_text)

    change_notes: list[str] = []
    old_org = [strip_wikilink(x) for x in as_list(props.get("org"))]
    new_org = [strip_wikilink(x) for x in as_list(payload.get("org"))]
    if new_org and set(new_org) != set(old_org):
        if old_org:
            change_notes.append(f"組織更新：{' / '.join(old_org)} → {' / '.join(new_org)}")
        props["org"] = normalize_wikilink_list(payload.get("org"))

    scalar_map = [
        ("department", "department", "部門"),
        ("job_title", "job-title", "職稱"),
        ("mobile", "mobile", "手機"),
        ("phone", "phone", "市話"),
        ("email", "email", "Email"),
        ("line_id", "line-id", "LINE"),
        ("website", "website", "網站"),
        ("address", "address", "地址"),
    ]
    for payload_key, prop_key, label in scalar_map:
        new_val = job_title_input if payload_key == "job_title" else str(payload.get(payload_key) or "").strip()
        old_val = str(props.get(prop_key) or "").strip()
        if new_val and new_val != old_val:
            if old_val:
                change_notes.append(f"{label}更新：{old_val} → {new_val}")
            props[prop_key] = new_val

    if payload.get("description"):
        props["description"] = str(payload["description"]).strip()

    for payload_key, prop_key in [
        ("type", "type"),
        ("loc", "loc"),
        ("topics", "topics"),
        ("introduced_by", "introduced-by"),
        ("related", "related"),
    ]:
        if payload.get(payload_key):
            merged = as_list(props.get(prop_key)) + as_list(payload.get(payload_key))
            props[prop_key] = normalize_wikilink_list(merged)

    if payload.get("aliases") or payload.get("alias"):
        props["alias"] = normalize_plain_list(
            as_list(props.get("alias")) + as_list(payload.get("aliases") or payload.get("alias"))
        )
    if payload.get("tags"):
        props["tags"] = normalize_tag_list(as_list(props.get("tags")) + as_list(payload.get("tags")))

    props["updated"] = ensure_date_link(today)
    existing_met_raw = [strip_wikilink(x) for x in as_list(props.get("met-dates"))]
    for candidate in (props.get("first-met"), props.get("last"), meeting_date):
        c = strip_wikilink(str(candidate or "")).strip()
        if c and c not in existing_met_raw:
            existing_met_raw.append(c)
    existing_met_raw.sort()
    props["met-dates"] = [ensure_date_link(d) for d in existing_met_raw]
    props["last"] = ensure_date_link(existing_met_raw[-1] if existing_met_raw else meeting_date)

    new_embeds: list[tuple[str, str]] = []
    if archived_images.get("front"):
        props["cover"] = archived_images["front"]
        new_embeds.append(("正面", archived_images["front"]))
    if archived_images.get("back"):
        props["card-back"] = archived_images["back"]
        new_embeds.append(("反面", archived_images["back"]))
    if new_embeds:
        body = prepend_image_in_block(body, person_name, new_embeds)

    if change_notes:
        body = refresh_quick_contact_section(body, props)

    meeting_label = str(payload.get("meeting_label") or "再次見面").strip()
    meeting_block = build_meeting_bullet(
        meeting_date=meeting_date,
        label=meeting_label,
        context=str(payload.get("met_context") or "").strip(),
        summary=str(payload.get("meeting_summary") or "").strip(),
        followup=str(payload.get("followup") or "").strip(),
        extra_notes=change_notes,
    )
    body = append_under_outliner_heading(body, "見面與互動紀錄", meeting_block)

    remarks = normalize_plain_list(payload.get("remarks"))
    if remarks:
        remark_block = "\n".join(f"\t- {r}" for r in remarks)
        body = append_under_outliner_heading(body, "備註與記憶點", remark_block)

    updated_md = render_properties(props) + "\n\n" + body.lstrip("\n")
    if not updated_md.endswith("\n"):
        updated_md += "\n"

    if not args.dry_run:
        target_path.write_text(updated_md, encoding="utf-8")

    archived_inbox = []
    if args.archive_inbox:
        archived_inbox = archive_inbox_files(
            as_list(payload.get("inbox_source_files")), graph, today, args.dry_run
        )

    print(
        json.dumps(
            {
                "status": "dry_run" if args.dry_run else "updated",
                "target_path": str(target_path),
                "page_name": target_path.stem.replace("___", "/"),
                "changes_detected": change_notes,
                "archived_images": archived_images,
                "archived_inbox": archived_inbox,
                "markdown": updated_md if args.dry_run else None,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
