#!/usr/bin/env python3
"""Create or update a Contact page in Logseq 2.0.4 DB Graph via official `logseq` CLI.

Strictly follows Logseq 2.0.4 DB conventions:
- Ensures typed properties & `Contact` schema tag exist (`upsert property` / `upsert tag`)
- Resolves real property `:ident` keywords dynamically via `list property --with-type`
- Upserts page with explicit `--update-tags '["Contact"]'` & `--update-properties '{...}'`
- Imports front/back card images natively into DB via `logseq upsert asset` (HEIC->JPG first)
- Writes structured contact summary, meeting log & remarks via `logseq upsert block --blocks-file`
- Creates follow-up action items via `logseq upsert task --status todo` (no TODO marker in content!)
- Optionally archives `00inbox/cards/` files to `00inbox/_archive/cards/YYYY-MM-DD/`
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
import tempfile
from pathlib import Path
from typing import Any

CONVERT_TO_JPG_EXTS = {".heic", ".heif", ".tif", ".tiff"}

CONTACT_SCHEMA_PROPERTIES: list[tuple[str, str, str]] = [
    ("type", "default", "many"),
    ("org", "default", "many"),
    ("department", "default", "one"),
    ("job-title", "default", "one"),
    ("mobile", "default", "one"),
    ("phone", "default", "one"),
    ("email", "default", "one"),
    ("line-id", "default", "one"),
    ("website", "url", "one"),
    ("loc", "default", "many"),
    ("address", "default", "one"),
    ("topics", "default", "many"),
    ("introduced-by", "default", "many"),
    ("first-met", "date", "one"),
    ("last-met", "date", "one"),
    ("met-dates", "date", "many"),
    ("met-context", "default", "one"),
    ("related", "default", "many"),
]


def find_logseq_bin() -> str:
    found = shutil.which("logseq")
    if found:
        return found
    cand = Path.home() / ".local" / "bin" / "logseq"
    if cand.is_file():
        return str(cand)
    raise RuntimeError("找不到 `logseq` CLI，請確認已安裝 Logseq 2.0.4。")


def run_logseq(logseq_bin: str, args: list[str], root_dir: str = "", dry_run: bool = False) -> Any:
    cmd = [logseq_bin]
    if root_dir:
        cmd.extend(["--root-dir", root_dir])
    cmd.extend([*args, "-o", "json"])
    if dry_run:
        return {"dry_run_cmd": cmd}
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    stdout = proc.stdout.strip()
    if proc.returncode != 0:
        raise RuntimeError(f"logseq CLI failed ({proc.returncode}): {' '.join(cmd)}\n{stdout}\n{proc.stderr.strip()}")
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
        return {"raw": stdout}


def strip_wikilink(val: str) -> str:
    s = str(val or "").strip().strip('"').strip("'")
    if s.startswith("[[") and s.endswith("]]"):
        return s[2:-2].split("|", 1)[0].strip()
    return s


def as_clean_list(val: Any) -> list[str]:
    if isinstance(val, list):
        items = [strip_wikilink(x) for x in val]
    elif isinstance(val, str) and val.strip():
        items = [strip_wikilink(x) for x in val.split(",")]
    else:
        items = []
    out: list[str] = []
    seen: set[str] = set()
    for it in items:
        if it and it.lower() not in seen:
            seen.add(it.lower())
            out.append(it)
    return out


def edn_quote(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def edn_value(val: Any) -> str:
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, (int, float)):
        return str(val)
    if isinstance(val, list):
        return "[" + " ".join(edn_value(x) for x in val) + "]"
    return edn_quote(str(val))


def build_edn_map(prop_values: dict[str, Any], ident_map: dict[str, str]) -> str:
    pairs: list[str] = []
    for key, val in prop_values.items():
        if val in ("", [], None):
            continue
        ident = ident_map.get(key.lower())
        if not ident:
            ident = ":logseq.property/description" if key == "description" else f":user.property/{key}"
        if not ident.startswith(":"):
            ident = ":" + ident
        pairs.append(f"{ident} {edn_value(val)}")
    return "{" + " ".join(pairs) + "}"


def resolve_property_idents(logseq_bin: str, graph: str, root_dir: str, dry_run: bool) -> dict[str, str]:
    if dry_run:
        return {"description": ":logseq.property/description"}
    resp = run_logseq(
        logseq_bin,
        ["list", "property", "--graph", graph, "--with-type", "--include-built-in"],
        root_dir=root_dir,
    )
    items: list[Any] = []
    if isinstance(resp, list):
        items = resp
    elif isinstance(resp, dict):
        for k in ("data", "properties", "items", "result"):
            if isinstance(resp.get(k), list):
                items = resp[k]
                break
    ident_map: dict[str, str] = {"description": ":logseq.property/description"}
    for it in items:
        if not isinstance(it, dict):
            continue
        title = str(it.get("title") or it.get("name") or "").strip().lower()
        ident = str(it.get("ident") or it.get("db/ident") or "").strip()
        if title and ident:
            ident_map[title] = ident if ident.startswith(":") else f":{ident}"
    return ident_map


def ensure_contact_schema(logseq_bin: str, graph: str, root_dir: str, dry_run: bool, cmds_log: list) -> None:
    existing_idents = resolve_property_idents(logseq_bin, graph, root_dir, dry_run)
    for prop_name, prop_type, card in CONTACT_SCHEMA_PROPERTIES:
        if not dry_run and prop_name.lower() in existing_idents:
            continue
        try:
            res = run_logseq(
                logseq_bin,
                ["upsert", "property", "--graph", graph, "--name", prop_name, "--type", prop_type, "--cardinality", card],
                root_dir=root_dir,
                dry_run=dry_run,
            )
            if dry_run:
                cmds_log.append(res["dry_run_cmd"])
        except RuntimeError as exc:
            if "built-in property" not in str(exc) and "already exists" not in str(exc).lower():
                raise
    prop_names_edn = "[" + " ".join(edn_quote(p[0]) for p in CONTACT_SCHEMA_PROPERTIES) + "]"
    try:
        res = run_logseq(
            logseq_bin,
            ["upsert", "tag", "--graph", graph, "--name", "Contact", "--add-properties", prop_names_edn],
            root_dir=root_dir,
            dry_run=dry_run,
        )
        if dry_run:
            cmds_log.append(res["dry_run_cmd"])
    except RuntimeError:
        run_logseq(logseq_bin, ["upsert", "tag", "--graph", graph, "--name", "Contact"], root_dir=root_dir, dry_run=dry_run)
        for prop_name, _, _ in CONTACT_SCHEMA_PROPERTIES:
            try:
                run_logseq(
                    logseq_bin,
                    ["upsert", "tag", "--graph", graph, "--name", "Contact", "--add-properties", f"[{edn_quote(prop_name)}]"],
                    root_dir=root_dir,
                    dry_run=dry_run,
                )
            except RuntimeError:
                pass


def prepare_asset_file(src_path: Path, staging_dir: Path, date_str: str, person_name: str, side_label: str, dry_run: bool) -> Path:
    src_ext = src_path.suffix.lower()
    safe_person = re.sub(r'[\\/:*?"<>|]+', "_", person_name.strip()) or "card"
    target_ext = ".jpg" if src_ext in CONVERT_TO_JPG_EXTS else src_ext
    out_path = staging_dir / f"{date_str}_{safe_person}_{side_label}{target_ext}"
    if dry_run:
        return out_path
    staging_dir.mkdir(parents=True, exist_ok=True)
    if src_ext in CONVERT_TO_JPG_EXTS and shutil.which("sips"):
        proc = subprocess.run(
            ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "88", str(src_path), "--out", str(out_path)],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"sips failed converting {src_path}: {proc.stderr.strip()}")
    else:
        shutil.copy2(src_path, out_path)
    return out_path


def build_contact_blocks(payload: dict[str, Any], mode: str, meeting_date: str) -> str:
    orgs = as_clean_list(payload.get("org"))
    dept = str(payload.get("department") or "").strip()
    job_title = str(payload.get("job_title") or payload.get("title") or "").strip()
    role_bits = [p for p in [" / ".join(orgs), dept, job_title] if p]

    mobile = str(payload.get("mobile") or "").strip()
    phone = str(payload.get("phone") or "").strip()
    email = str(payload.get("email") or "").strip()
    line_id = str(payload.get("line_id") or "").strip()
    address = str(payload.get("address") or "").strip()
    website = str(payload.get("website") or "").strip()
    met_context = str(payload.get("met_context") or "").strip()
    meeting_summary = str(payload.get("meeting_summary") or "").strip()
    remarks = as_clean_list(payload.get("remarks"))
    aliases = as_clean_list(payload.get("aliases") or payload.get("alias"))

    lines: list[str] = []
    if mode == "create":
        lines.append("- ## 快速聯絡")
        if aliases:
            lines.append(f"  - **別名**：{', '.join(aliases)}")
        lines.append(f"  - **組織／職稱**：{' — '.join(role_bits)}" if role_bits else "  - **組織／職稱**：")
        lines.append(f"  - **手機**：{mobile}")
        lines.append(f"  - **市話**：{phone}")
        lines.append(f"  - **Email**：{email}")
        lines.append(f"  - **LINE**：{line_id}")
        lines.append(f"  - **地址**：{address}")
        lines.append(f"  - **網站**：{website}")
        lines.append("- ## 見面與互動紀錄")
        label = str(payload.get("meeting_label") or "初次見面").strip()
        lines.append(f"  - **{meeting_date}｜{label}**")
        lines.append(f"    - **場景**：{met_context}")
        lines.append(f"    - **互動重點**：{meeting_summary}")
        if remarks:
            lines.append("- ## 備註與記憶點")
            for r in remarks:
                lines.append(f"  - {r}")
    else:
        label = str(payload.get("meeting_label") or "再次見面").strip()
        lines.append(f"- **{meeting_date}｜{label}**")
        if met_context:
            lines.append(f"  - **場景**：{met_context}")
        if meeting_summary:
            lines.append(f"  - **互動重點**：{meeting_summary}")
        if role_bits:
            lines.append(f"  - **最新組織／職稱**：{' — '.join(role_bits)}")
        for r in remarks:
            lines.append(f"  - **備註**：{r}")

    return "\n".join(lines) + "\n"


def archive_inbox_files(inbox_files: list[str], inbox_cards_root: Path, today: str, dry_run: bool) -> list[dict[str, str]]:
    moved: list[dict[str, str]] = []
    archive_dir = inbox_cards_root.parent / "_archive" / "cards" / today
    for raw in inbox_files:
        src = Path(os.path.expanduser(raw)).resolve()
        if not src.exists():
            continue
        try:
            src.relative_to(inbox_cards_root.resolve())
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
    default_inbox_base = os.getenv("ZENLIFE_INBOX_DIR", str(Path.home() / "logseq" / "00inbox"))
    parser = argparse.ArgumentParser(description="Create or update a Logseq 2.0.4 DB Contact page.")
    parser.add_argument(
        "--graph",
        "-g",
        default=os.getenv("LOGSEQ_GRAPH", ""),
        required=not os.getenv("LOGSEQ_GRAPH"),
        help="Logseq 2.0.4 DB Graph name.",
    )
    parser.add_argument("--root-dir", default=os.getenv("LOGSEQ_CLI_ROOT_DIR", ""), help="Optional Logseq CLI root dir.")
    parser.add_argument("--mode", choices=["create", "update"], required=True, help="create or update.")
    parser.add_argument("--data", required=True, help="Path to JSON payload file (or '-' for stdin).")
    parser.add_argument("--target-page", default="", help="Existing page title (required for --mode update).")
    parser.add_argument("--prefix", default="", help="Optional page title prefix (no '/' allowed in Logseq 2.0.4; default empty -> '<Name>').")
    parser.add_argument("--inbox-dir", default=os.path.join(default_inbox_base, "cards"), help="External cards inbox dir.")
    parser.add_argument("--archive-inbox", action="store_true", help="Archive processed 00inbox/cards/ files.")
    parser.add_argument("--skip-schema", action="store_true", help="Skip ensuring Contact properties/tag schema.")
    parser.add_argument("--dry-run", action="store_true", help="Preview CLI operations without writing to DB.")
    args = parser.parse_args()

    raw_json = sys.stdin.read() if args.data == "-" else Path(args.data).read_text(encoding="utf-8")
    payload: dict[str, Any] = json.loads(raw_json)

    today = dt.date.today().isoformat()
    person_name = str(payload.get("name") or "").strip()
    if not person_name:
        print(json.dumps({"error": "JSON payload must include non-empty 'name'."}, ensure_ascii=False))
        return 2

    meeting_date = strip_wikilink(str(payload.get("meeting_date") or payload.get("first_met") or today))

    if args.mode == "create":
        custom_page = str(payload.get("page_name") or "").strip().replace("/", " - ")
        if custom_page:
            page_name = custom_page
        else:
            pfx = args.prefix.strip().replace("/", " - ")
            page_name = f"{pfx} {person_name}".strip() if pfx else person_name
    else:
        page_name = (args.target_page.strip() or str(payload.get("page_name") or "").strip()).replace("/", " - ")
        if not page_name:
            print(json.dumps({"error": "--target-page is required for --mode update."}, ensure_ascii=False))
            return 2

    logseq_bin = find_logseq_bin()
    dry_cmds: list[list[str]] = []

    if not args.skip_schema:
        ensure_contact_schema(logseq_bin, args.graph, args.root_dir, args.dry_run, dry_cmds)

    ident_map = resolve_property_idents(logseq_bin, args.graph, args.root_dir, args.dry_run)

    prop_values: dict[str, Any] = {
        "type": as_clean_list(payload.get("type")),
        "org": as_clean_list(payload.get("org")),
        "department": str(payload.get("department") or "").strip(),
        "job-title": str(payload.get("job_title") or payload.get("title") or "").strip(),
        "mobile": str(payload.get("mobile") or "").strip(),
        "phone": str(payload.get("phone") or "").strip(),
        "email": str(payload.get("email") or "").strip(),
        "line-id": str(payload.get("line_id") or "").strip(),
        "website": str(payload.get("website") or "").strip(),
        "loc": as_clean_list(payload.get("loc")),
        "address": str(payload.get("address") or "").strip(),
        "topics": as_clean_list(payload.get("topics")),
        "introduced-by": as_clean_list(payload.get("introduced_by")),
        "related": as_clean_list(payload.get("related")),
        "met-context": str(payload.get("met_context") or "").strip(),
        "description": str(payload.get("description") or "").strip(),
        "last-met": meeting_date,
    }
    if args.mode == "create":
        first_met = strip_wikilink(str(payload.get("first_met") or meeting_date))
        prop_values["first-met"] = first_met
        prop_values["met-dates"] = sorted({first_met, meeting_date})

    edn_props = build_edn_map(prop_values, ident_map)
    page_args = ["upsert", "page", "--graph", args.graph, "--page", page_name, "--update-tags", '["Contact"]']
    if edn_props != "{}":
        page_args.extend(["--update-properties", edn_props])
    res_page = run_logseq(logseq_bin, page_args, root_dir=args.root_dir, dry_run=args.dry_run)
    if args.dry_run:
        dry_cmds.append(res_page["dry_run_cmd"])

    # Import card images via `logseq upsert asset`
    imported_assets: dict[str, str] = {}
    with tempfile.TemporaryDirectory(prefix="logseq_card_asset_") as tmpdir:
        for side_key, side_label in (("front_image", "正"), ("back_image", "反")):
            raw_img = str(payload.get(side_key) or "").strip()
            if not raw_img:
                continue
            src = Path(os.path.expanduser(raw_img)).resolve()
            asset_file = prepare_asset_file(src, Path(tmpdir), meeting_date, person_name, side_label, args.dry_run)
            res_asset = run_logseq(
                logseq_bin,
                ["upsert", "asset", "--graph", args.graph, "--path", str(asset_file), "--target-page", page_name],
                root_dir=args.root_dir,
                dry_run=args.dry_run,
            )
            imported_assets[side_key] = str(asset_file.name)
            if args.dry_run:
                dry_cmds.append(res_asset["dry_run_cmd"])

        # Write structured outline blocks via `--blocks-file`
        blocks_md = build_contact_blocks(payload, args.mode, meeting_date)
        blocks_file = Path(tmpdir) / "contact_blocks.md"
        blocks_file.write_text(blocks_md, encoding="utf-8")
        res_blocks = run_logseq(
            logseq_bin,
            ["upsert", "block", "--graph", args.graph, "--target-page", page_name, "--blocks-file", str(blocks_file)],
            root_dir=args.root_dir,
            dry_run=args.dry_run,
        )
        if args.dry_run:
            dry_cmds.append(res_blocks["dry_run_cmd"])

    # Follow-up task via `logseq upsert task` (no TODO marker in content)
    followup = re.sub(r"^(?:TODO|DOING|DONE)\s+", "", str(payload.get("followup") or "").strip(), flags=re.I)
    created_task = None
    if followup:
        res_task = run_logseq(
            logseq_bin,
            ["upsert", "task", "--graph", args.graph, "--target-page", page_name, "--content", f"跟進 {person_name}：{followup}", "--status", "todo"],
            root_dir=args.root_dir,
            dry_run=args.dry_run,
        )
        created_task = followup
        if args.dry_run:
            dry_cmds.append(res_task["dry_run_cmd"])

    archived_inbox = []
    if args.archive_inbox:
        archived_inbox = archive_inbox_files(
            as_clean_list(payload.get("inbox_source_files")),
            Path(os.path.expanduser(args.inbox_dir)),
            today,
            args.dry_run,
        )

    print(
        json.dumps(
            {
                "status": "dry_run" if args.dry_run else ("created" if args.mode == "create" else "updated"),
                "graph": args.graph,
                "page_name": page_name,
                "imported_assets": imported_assets,
                "followup_task": created_task,
                "archived_inbox": archived_inbox,
                "blocks_preview": blocks_md if args.dry_run else None,
                "planned_cli_commands": dry_cmds if args.dry_run else None,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
