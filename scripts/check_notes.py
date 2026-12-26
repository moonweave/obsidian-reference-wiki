#!/usr/bin/env python3
"""Read-only quality lint for a Reference Obsidian Vault."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

from abstract_grounding import SUMMARY_HEADINGS, sections, summary_issues

LINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
PLACEHOLDER = re.compile(r"\{[a-z_][a-z0-9_]*\}")
TOP_LEVEL_HEADING = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)
EVIDENCE_LABEL = re.compile(r"\[(reported|modelled|calculated|author interpretation|synthesis)\]")
PAGE_ANCHOR = re.compile(r"\bPDF pp?\.\s*\d+")
VALID_TEXT_BASES = {"native-text", "OCR", "mixed", "supplied-excerpt"}
VALID_SOURCE_TEXT_STATUSES = {"available", "not supplied", "not reviewed", "stale"}
VALID_SOURCE_TEXT_STORAGE = {"external", "vault-local", "not supplied", "not reviewed"}
VALID_PAGE_MAPS = {"pdf-page-comments", "section-only", "not provided"}
VALID_REFERENCE_KINDS = {"paper", "report", "web-page", "standard", "dataset", "other"}
VALID_REVIEW_STATUSES = {"not-reviewed", "partial", "reviewed"}
# A library summary that covers the full text must be a reviewed dossier instead.
from reference_schema import BASES, enabled, problems, reader_body

VALID_SUMMARY_BASES = set().union(*BASES.values())
SOURCE_TEXT_HASH = re.compile(r"^sha256:[0-9a-f]{64}$")
SOURCE_TEXT_MANIFEST_TYPE = "source-text-manifest"
REFERENCE_PROFILE_TYPE = "reference-profile"
PRESET_ORGANIZATIONS = {
    "notes-only": "paper-first",
    "searchable-library": "balanced",
    "knowledge-network": "concept-network",
}
REQUIRED_SOURCE_HEADING_GROUPS = (
    ("## Reference map", "## Paper map"),
    ("## Abstract and scope",),
    ("## Method described or used by this source", "## Method as used in this paper"),
    ("### Measurement and analysis",),
    ("## Background theory and model",),
    ("## Reported evidence or results",),
    ("### Evidence ledger",),
    ("## Limitations as supplied",),
    ("## Derived source text",),
    ("## Extraction and review trace",),
)
CURRENT_PROMOTED_TYPES = {
    "Claim — ": "reference-claim",
    "Evidence — ": "reference-evidence",
    "Method — ": "reference-method",
    "Theory — ": "reference-theory",
    "Limitation — ": "reference-limitation",
    "Theme — ": "reference-theme",
    "Question — ": "reference-question",
}
GROUNDED_PREFIXES = {"Claim — ", "Evidence — ", "Method — ", "Theory — ", "Limitation — "}


def has_source_anchor(text: str, kind: str) -> bool:
    """Recognize locators appropriate to the canonical source, not its filename."""
    if PAGE_ANCHOR.search(text):
        return True
    if kind == "paper":
        return False
    section = r"(?:§\s*[\w.-]+|\b(?:section|heading|paragraph|clause|table)\s*[:#]?\s+[\w.-]+)"
    if kind == "dataset":
        return bool(re.search(r"\b(?:version|release)\s*[:#]?\s+[\w.-]+", text, re.I)
                    and re.search(r"\b(?:record|row|column|field|table)\s*[:#]?\s+[\w.-]+", text, re.I))
    return bool(re.search(section, text, re.I))


def frontmatter(text: str) -> dict[str, str]:
    match = FRONTMATTER.match(text)
    if not match:
        return {}
    values: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip()
    return values


def note_aliases(text: str) -> list[str]:
    """Read Obsidian's scalar, flow-list and block-list alias properties."""
    match = FRONTMATTER.match(text)
    if not match:
        return []
    field = re.search(r"(?m)^alias(?:es)?:[ \t]*(.*)$", match.group(1))
    if not field:
        return []
    value = field.group(1).strip()
    if value.startswith("[") and value.endswith("]"):
        tokens = re.findall(r'\s*("(?:[^"\\]|\\.)*"|\'(?:[^\']|\'\')*\'|[^,]+)', value[1:-1])
    elif value:
        tokens = [value]
    else:
        tokens = []
        for line in match.group(1)[field.end():].splitlines():
            if not line.strip():
                continue
            item = re.match(r"^\s*-\s+(.+)$", line)
            if not item:
                break
            tokens.append(item.group(1))
    return [token.strip().strip("\"'").replace("''", "'") for token in tokens if token.strip()]


def link_candidates(target: str, source: Path, root: Path,
                    name_paths: dict[str, list[Path]],
                    alias_paths: dict[str, list[Path]]) -> list[Path]:
    root = root.resolve()
    if "/" in target:
        relative = Path(target)
        if relative.is_absolute():
            return []
        for base in (root, source.parent):
            path = base / (str(relative) + ".md") if not target.endswith(".md") else base / relative
            if path.resolve().is_relative_to(root) and path.is_file():
                return [path.resolve()]
        return []
    name = target[:-3] if target.endswith(".md") else target
    return name_paths.get(name, []) or alias_paths.get(target, [])


def prose(text: str) -> str:
    """Exclude Markdown code examples from structural note checks."""
    lines = []
    fence = None
    for line in text.splitlines(keepends=True):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line.rstrip("\n"))
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            lines.append("\n")
        elif marker:
            fence = marker[1]
            lines.append("\n")
        else:
            lines.append(line)
    return re.sub(r"(`+)(?!`)(.+?)(?<!`)\1(?!`)", "", "".join(lines), flags=re.DOTALL)


def placeholder_text(text: str) -> str:
    """TeX brace groups are mathematical notation, not template variables."""
    return re.sub(r"(?<!\\)\${1,2}.*?(?<!\\)\${1,2}", "", prose(text), flags=re.DOTALL)


def not_provided(value: str) -> bool:
    return value.strip().lower() in {"", "not provided", "not supplied", "unknown"}


def review_status(meta: dict[str, str]) -> str:
    return meta.get("review_status", meta.get("status", "")).replace(" ", "-")


def first_heading(text: str, headings: tuple[str, ...]) -> str | None:
    return next((heading for heading in headings if heading in text), None)


def source_notes(root: Path) -> list[Path]:
    return sorted(
        path
        for path in root.rglob("*.md")
        if "_templates" not in path.parts
        and any(
            part in {"Sources", "Papers"}
            or part.endswith(" Sources")
            or part.endswith(" Papers")
            for part in path.parts
        )
        and path.stem.startswith(("Paper — ", "Source — "))
    )


def library_records(root: Path, library_scope: str) -> list[Path]:
    return sorted(
        path
        for path in (root / library_scope).rglob("*.md")
        if frontmatter(path.read_text(encoding="utf-8")).get("type") == "reference-record"
    )


def check_library_record(path: Path, root: Path, text: str, meta: dict[str, str]) -> list[str]:
    relative = path.relative_to(root)
    errors: list[str] = []
    if meta.get("reference_kind") not in VALID_REFERENCE_KINDS:
        errors.append(f"invalid reference_kind: {relative}")
    if not meta.get("canonical_location"):
        errors.append(f"missing canonical_location: {relative}")
    for key in ("reviewed_scope", "unreviewed_scope"):
        if not substantive(meta.get(key, "")):
            errors.append(f"missing {key}: {relative}")
    summary_basis = meta.get("summary_basis", "")
    if summary_basis not in VALID_SUMMARY_BASES:
        errors.append(f"invalid summary_basis: {relative} -> {summary_basis or 'missing'}")
    basis = meta.get("source_text_basis", "")
    if basis not in VALID_TEXT_BASES and not (basis == "unknown" and meta.get("review_status") == "not-reviewed"):
        errors.append(f"invalid source_text_basis: {relative} -> {basis or 'missing'}")
    # Available source text needs the manifest and hash checks of a reviewed dossier.
    if meta.get("source_text_status") not in {"not supplied", "not reviewed"}:
        errors.append(f"library record claims source text without a reviewed dossier: {relative}")
    if meta.get("source_text_storage") not in {"not supplied", "not reviewed", "external", "vault-local"}:
        errors.append(f"invalid source_text_storage: {relative}")
    if not substantive(section_preamble(text, "## Extraction and review trace")):
        errors.append(f"source review trace is not supplied: {relative}")
    abstracts = [text[start:end].strip() for name, _, start, end in sections(text) if name == "Abstract"]
    if len(abstracts) > 1 or "" in abstracts:
        errors.append(f"empty or duplicate Abstract section: {relative}")
    if not abstracts and "abstract captured" in meta.get("reviewed_scope", "").lower():
        errors.append(f"reviewed_scope claims a missing abstract: {relative}")
    active_summary = any(
        name in SUMMARY_HEADINGS and text[start:end].strip()
        for name, _, start, end in sections(text)
    )
    if meta.get("review_status") == "not-reviewed" and (summary_basis != "none" or active_summary):
        errors.append(f"not-reviewed library record must not carry a summary: {relative}")
    if meta.get("review_status") == "partial" and summary_basis == "none":
        errors.append(f"partial library record must name its summary_basis: {relative}")
    if meta.get("review_status") == "partial" and summary_basis in {"abstract", "sections"}:
        errors.extend(
            f"{issue}: {relative} / {heading}"
            for heading, issue in summary_issues(text, check_quotes=summary_basis == "abstract")
        )
    return errors


def in_domain(path: Path, domain: str) -> bool:
    return any(part == domain or part.endswith(f" {domain}") for part in path.parts)


def evidence_bullets(section: str) -> list[str]:
    bullets: list[str] = []
    current = ""
    for line in section.splitlines():
        if re.match(r"^\s*-\s+", line):
            if current:
                bullets.append(current)
            current = line.strip()
        elif current and line.strip():
            current += f" {line.strip()}"
    if current:
        bullets.append(current)
    return bullets


def section_preamble(text: str, heading: str) -> str:
    match = re.search(
        rf"^{re.escape(heading)}\s*\n(.*?)(?=^#{{2,3}}\s|\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    return match.group(1).strip() if match else ""


def substantive(value: str) -> bool:
    normalized = re.sub(r"[`*_]", "", value).strip().lower().rstrip(".")
    return normalized not in {"", "not provided", "not supplied", "not reviewed", "unknown", "n/a"}


def check(
    root: Path,
    expected_sources: int | None = None,
    expect_profile: bool = False,
    scope_prefix: str | None = None,
    library_scope: str | None = None,
) -> dict[str, object]:
    root = root.resolve()
    errors: list[str] = []
    warnings: list[str] = []
    schema_mode = os.environ.get("REFERENCE_SCHEMA_MODE", "compat")
    if schema_mode not in {"compat", "current"}:
        return {
            "status": "fail",
            "schema_mode": schema_mode,
            "errors": ["REFERENCE_SCHEMA_MODE must be compat or current"],
        }
    current_schema = schema_mode == "current"
    # Obsidian does not index dot-directories; skip them only in library mode so
    # existing Vault results are unchanged.
    all_notes = sorted(
        path
        for path in root.rglob("*.md")
        if not {"_templates", "templates"}.intersection(path.relative_to(root).parts)
        and not (library_scope and any(part.startswith(".") for part in path.relative_to(root).parts))
    )
    notes = [path for path in all_notes if scope_prefix is None or scope_prefix in path.relative_to(root).parts]
    name_paths: dict[str, list[Path]] = {}
    for path in all_notes:
        name_paths.setdefault(path.stem, []).append(path)
    alias_paths: dict[str, list[Path]] = {}
    for path in all_notes:
        for alias in set(note_aliases(path.read_text(encoding="utf-8"))):
            alias_paths.setdefault(alias, []).append(path)
    if library_scope and not (root / library_scope).is_dir():
        errors.append(f"library scope is not a folder: {library_scope}")
    scoped = (
        set(library_records(root, library_scope))
        if library_scope and (root / library_scope).is_dir()
        else set()
    )
    # A Paper/Source dossier keeps the full dossier rules even inside the library scope.
    dossiers = {path for path in scoped if path.stem.startswith(("Paper — ", "Source — "))}
    library = scoped - dossiers
    references = sorted(path for path in set(source_notes(root)) | scoped if path in notes)
    profiles = [
        path
        for path in notes
        if frontmatter(path.read_text(encoding="utf-8")).get("type")
        == REFERENCE_PROFILE_TYPE
    ]

    for name, paths in sorted(name_paths.items()):
        if len(paths) > 1:
            locations = ", ".join(str(path.relative_to(root)) for path in paths)
            reference_owned = any(
                frontmatter(path.read_text(encoding="utf-8")).get("type", "").startswith("reference-")
                or frontmatter(path.read_text(encoding="utf-8")).get("type") == SOURCE_TEXT_MANIFEST_TYPE
                or path in references for path in paths
            )
            diagnostics = warnings if library_scope and not reference_owned else errors
            diagnostics.append(f"duplicate Markdown basename: {name} ({locations})")

    for path in notes:
        text = path.read_text(encoding="utf-8")
        if PLACEHOLDER.search(path.stem) or PLACEHOLDER.search(placeholder_text(text)):
            errors.append(f"unresolved template placeholder: {path.relative_to(root)}")
        if any(heading.strip() == path.stem for heading in TOP_LEVEL_HEADING.findall(prose(text))):
            errors.append(f"filename-mirroring top-level heading: {path.relative_to(root)}")
        for target in LINK.findall(prose(text)):
            target = target.strip()
            candidates = link_candidates(target, path, root, name_paths, alias_paths)
            if not candidates:
                errors.append(f"unresolved wikilink: {path.relative_to(root)} -> {target.strip()}")
            elif len(candidates) > 1:
                locations = ", ".join(str(candidate.relative_to(root)) for candidate in candidates)
                errors.append(f"ambiguous wikilink: {path.relative_to(root)} -> {target} ({locations})")

    if expect_profile and len(profiles) != 1:
        errors.append(f"reference profile count mismatch: expected 1, found {len(profiles)}")
    if len(profiles) > 1:
        errors.append(f"multiple reference profiles found: {len(profiles)}")
    for path in profiles:
        meta = frontmatter(path.read_text(encoding="utf-8"))
        relative = path.relative_to(root)
        if current_schema and "profile_contract_version" in meta:
            errors.append(f"legacy profile_contract_version is not allowed in current schema: {relative}")
        version_key = "profile_schema_version" if current_schema else (
            "profile_schema_version" if meta.get("profile_schema_version") else "profile_contract_version"
        )
        for key in (
            version_key,
            "preset",
            "organization_mode",
            "source_text_policy",
            "source_text_availability",
            "source_text_storage",
            "preset_status",
            "sharing",
            "sync_exposure",
        ):
            if not meta.get(key):
                errors.append(f"missing {key}: {relative}")
        preset = meta.get("preset", "")
        organization = meta.get("organization_mode", "")
        policy = meta.get("source_text_policy", "")
        availability = meta.get("source_text_availability", "")
        storage = meta.get("source_text_storage", "")
        status = meta.get("preset_status", "")
        sharing = meta.get("sharing", "")
        exposure = meta.get("sync_exposure", "")
        if meta.get(version_key) != "1":
            errors.append(f"invalid {version_key}: {relative}")
        if preset not in PRESET_ORGANIZATIONS:
            errors.append(f"invalid preset: {relative} -> {preset or 'missing'}")
        elif organization != PRESET_ORGANIZATIONS[preset]:
            errors.append(f"preset organization mismatch: {relative}")
        if sharing not in {"private", "shared", "published"}:
            errors.append(f"invalid profile sharing: {relative}")
        if exposure not in {"none", "controlled", "public", "uncertain"}:
            errors.append(f"invalid profile sync_exposure: {relative}")
        if availability not in {"available", "unavailable"}:
            errors.append(f"invalid source_text_availability: {relative}")
        if preset == "notes-only":
            if (policy, storage, status) != ("omit", "not-applicable", "ready"):
                errors.append(f"notes-only profile state mismatch: {relative}")
        elif preset in {"searchable-library", "knowledge-network"}:
            if policy != "searchable":
                errors.append(f"searchable preset policy mismatch: {relative}")
            if availability == "available":
                if storage not in {"vault-local", "external"} or status != "ready":
                    errors.append(f"available searchable profile state mismatch: {relative}")
                if (
                    sharing in {"shared", "published"}
                    or exposure in {"public", "uncertain"}
                ) and storage != "external":
                    errors.append(f"unsafe searchable profile storage: {relative}")
            elif availability == "unavailable" and (
                storage != "not supplied" or status != "pending-source-text"
            ):
                errors.append(f"pending searchable profile state mismatch: {relative}")
        if "## Next action" not in path.read_text(encoding="utf-8"):
            errors.append(f"reference profile missing next action: {relative}")

    if profiles:
        indexes = [path for path in notes if path.stem == "Reference Index"]
        if len(indexes) != 1 or "[[Reference Profile]]" not in indexes[0].read_text(encoding="utf-8"):
            errors.append("Reference Index must link exactly one Reference Profile")
        elif current_schema and frontmatter(indexes[0].read_text(encoding="utf-8")).get("type") != "reference-index":
            errors.append("Reference Index must use type reference-index in current schema")

    if current_schema:
        for path in notes:
            if path.stem.startswith("Reading Queue") and frontmatter(path.read_text(encoding="utf-8")).get("type") != "reference-reading-queue":
                errors.append(f"Reading Queue must use type reference-reading-queue: {path.relative_to(root)}")

    manifests = [
        path
        for path in notes
        if frontmatter(path.read_text(encoding="utf-8")).get("type") == SOURCE_TEXT_MANIFEST_TYPE
    ]
    manifest_names = {path.stem for path in manifests}
    manifest_sources: dict[str, str] = {}
    manifest_metadata: dict[str, dict[str, str]] = {}
    for path in manifests:
        text = path.read_text(encoding="utf-8")
        meta = frontmatter(text)
        manifest_metadata[path.stem] = meta
        relative = path.relative_to(root)
        if current_schema and not path.stem.startswith("Source Text Manifest — "):
            errors.append(f"legacy source-text manifest name is not allowed in current schema: {relative}")
        if meta.get("status") not in {"available", "stale"}:
            errors.append(f"invalid source-text manifest status: {relative}")
        for key in (
            "canonical_location",
            "source_text_storage",
            "source_text_location",
            "source_text_basis",
            "source_text_hash",
            "source_text_page_map",
        ):
            if not meta.get(key):
                errors.append(f"missing {key}: {relative}")
        if meta.get("source_text_basis") not in VALID_TEXT_BASES:
            errors.append(f"invalid source_text_basis: {relative} -> {meta.get('source_text_basis', '')}")
        if meta.get("source_text_storage") not in {"external", "vault-local"}:
            errors.append(f"invalid source_text_storage: {relative} -> {meta.get('source_text_storage', '')}")
        if meta.get("source_text_page_map") not in VALID_PAGE_MAPS:
            errors.append(f"invalid source_text_page_map: {relative} -> {meta.get('source_text_page_map', '')}")
        if not SOURCE_TEXT_HASH.fullmatch(meta.get("source_text_hash", "")):
            errors.append(f"invalid source_text_hash: {relative}")
        source_targets = sorted({
            candidate.stem
            for target in LINK.findall(prose(text))
            for candidate in link_candidates(target.strip(), path, root, name_paths, alias_paths)
            if candidate in references
        })
        if len(source_targets) != 1:
            errors.append(f"source-text manifest must link exactly one Paper/Source: {relative}")
        else:
            manifest_sources[path.stem] = source_targets[0]

    reviewed = 0
    partial = 0
    captured = 0
    for path in references:
        text = path.read_text(encoding="utf-8")
        meta = frontmatter(text)
        status = review_status(meta)
        if path in library:
            if enabled(root):
                body = text.partition("\n---\n")[2]
                errors.extend(f"{path.relative_to(root)}: {issue}" for issue in problems(meta, body))
                try:
                    if reader_body(meta, body) != body:
                        errors.append(f"refresh reader layout: {path.relative_to(root)}")
                except ValueError as exc:
                    errors.append(f"{path.relative_to(root)}: {exc}")
            # Library records keep the host Vault's legacy `status` field, so read only review_status.
            status = meta.get("review_status", "")
            if status not in VALID_REVIEW_STATUSES:
                errors.append(f"invalid source status: {path.relative_to(root)}")
                continue
            if status != "reviewed":
                errors.extend(check_library_record(path, root, text, meta))
                if status == "partial":
                    partial += 1
                else:
                    captured += 1
                continue
        if current_schema:
            if meta.get("type") != "reference-record":
                errors.append(f"invalid reference record type: {path.relative_to(root)}")
            if meta.get("reference_kind") not in VALID_REFERENCE_KINDS:
                errors.append(f"invalid reference_kind: {path.relative_to(root)}")
            if "status" in meta and path not in library:
                errors.append(f"legacy status field is not allowed in current schema: {path.relative_to(root)}")
        if not meta.get("canonical_location"):
            errors.append(f"missing canonical_location: {path.relative_to(root)}")
        if status == "not-reviewed":
            captured += 1
            if "Not reviewed" not in text or "## Capture reason" not in text:
                errors.append(f"invalid capture note: {path.relative_to(root)}")
            if meta.get("source_text_status") != "not supplied":
                errors.append(f"invalid source_text_status: {path.relative_to(root)}")
            if meta.get("source_text_storage") != "not supplied":
                errors.append(f"invalid source_text_storage: {path.relative_to(root)}")
            continue
        if status == "partial":
            partial += 1
        elif status == "reviewed":
            reviewed += 1
        else:
            errors.append(f"invalid source status: {path.relative_to(root)}")
        required_headings = REQUIRED_SOURCE_HEADING_GROUPS
        if meta.get("reference_kind", "paper") != "paper":
            required_headings = tuple(group for group in required_headings if group[0] not in {
                "## Method described or used by this source", "### Measurement and analysis",
                "## Background theory and model",
            })
        for headings in required_headings:
            if current_schema and headings[0] not in text:
                errors.append(f"missing {headings[0]}: {path.relative_to(root)}")
            elif not current_schema and not first_heading(text, headings):
                errors.append(f"missing {headings[0]}: {path.relative_to(root)}")
        for key in ("source_text_basis", "reviewed_scope", "unreviewed_scope"):
            if not meta.get(key):
                errors.append(f"missing {key}: {path.relative_to(root)}")
        source_text_status = meta.get("source_text_status", "")
        if source_text_status not in VALID_SOURCE_TEXT_STATUSES:
            errors.append(f"invalid source_text_status: {path.relative_to(root)} -> {source_text_status or 'missing'}")
        for key in ("source_text_storage", "source_text_location", "source_text_hash", "source_text_page_map", "source_text_manifest"):
            if not meta.get(key):
                errors.append(f"missing {key}: {path.relative_to(root)}")
        manifest_targets = list(
            dict.fromkeys(
                target.strip()
                for target in LINK.findall(prose(text))
                if target.strip() in manifest_names
            )
        )
        if source_text_status in {"available", "stale"}:
            if len(manifest_targets) != 1:
                errors.append(f"available source text missing manifest link: {path.relative_to(root)}")
            else:
                target = manifest_targets[0]
                if manifest_sources.get(target) != path.stem:
                    errors.append(f"source-text manifest points to a different source: {path.relative_to(root)} -> {target}")
                manifest_meta = manifest_metadata.get(target, {})
                for key in (
                    "canonical_location",
                    "source_text_storage",
                    "source_text_location",
                    "source_text_basis",
                    "source_text_hash",
                    "source_text_page_map",
                ):
                    if meta.get(key) != manifest_meta.get(key):
                        errors.append(
                            f"source-text manifest mismatch for {key}: {path.relative_to(root)} -> {target}"
                        )
                field_targets = LINK.findall(meta.get("source_text_manifest", ""))
                if field_targets != [target]:
                    errors.append(f"source_text_manifest field does not match body link: {path.relative_to(root)}")
            if not SOURCE_TEXT_HASH.fullmatch(meta.get("source_text_hash", "")):
                errors.append(f"invalid source_text_hash: {path.relative_to(root)}")
            if meta.get("source_text_storage") not in {"external", "vault-local"}:
                errors.append(f"invalid available source_text_storage: {path.relative_to(root)}")
            if not_provided(meta.get("source_text_location", "")):
                errors.append(f"missing available source_text_location: {path.relative_to(root)}")
            if meta.get("source_text_page_map") not in VALID_PAGE_MAPS - {"not provided"}:
                errors.append(f"invalid available source_text_page_map: {path.relative_to(root)}")
        elif source_text_status == "not supplied":
            if manifest_targets:
                errors.append(f"source_text_status not supplied but a manifest link exists: {path.relative_to(root)}")
            if meta.get("source_text_storage") != "not supplied":
                errors.append(f"source_text_status not supplied but storage differs: {path.relative_to(root)}")
            for key in ("source_text_location", "source_text_hash", "source_text_page_map", "source_text_manifest"):
                if not_provided(meta.get(key, "")) is False:
                    errors.append(f"source_text_status not supplied but {key} is populated: {path.relative_to(root)}")
        if meta.get("source_text_basis") not in VALID_TEXT_BASES:
            errors.append(
                f"invalid source_text_basis: {path.relative_to(root)} -> "
                f"{meta.get('source_text_basis', '') or 'missing'}"
            )
        if status == "reviewed":
            for headings, label in (
                (("## Reference map", "## Paper map"), "source reference map"),
                ("## Abstract and scope", "source abstract and scope"),
                ("### Procedure and variables", "source method"),
                ("### Measurement and analysis", "source measurement and analysis"),
                ("### Controls or baseline", "source controls or baseline"),
                ("## Background theory and model", "source theory or model"),
                ("## Reported evidence or results", "source evidence or results"),
                ("## Limitations as supplied", "source limitations"),
                ("## Extraction and review trace", "source review trace"),
            ):
                if meta.get("reference_kind", "paper") != "paper" and label in {
                    "source method", "source measurement and analysis", "source controls or baseline",
                    "source theory or model",
                }:
                    continue
                if isinstance(headings, str):
                    heading = headings
                else:
                    heading = first_heading(text, headings) or headings[0]
                if not substantive(section_preamble(text, heading)):
                    verb = "are" if label == "source limitations" else "is"
                    errors.append(f"{label} {verb} not supplied: {path.relative_to(root)}")
            if not has_source_anchor(text, meta.get("reference_kind", "paper")):
                errors.append(f"missing source anchor: {path.relative_to(root)}")
            if not EVIDENCE_LABEL.search(text):
                errors.append(f"missing evidence type label: {path.relative_to(root)}")
        ledger_match = re.search(
            r"^### Evidence ledger\s*\n(.*?)(?=^## |\Z)",
            text,
            re.MULTILINE | re.DOTALL,
        )
        if status == "reviewed" and ledger_match:
            bullets = evidence_bullets(ledger_match.group(1))
            if not bullets:
                errors.append(f"empty evidence ledger: {path.relative_to(root)}")
            for index, bullet in enumerate(bullets, start=1):
                lower = bullet.lower()
                if "not supplied" in lower or "not reviewed" in lower:
                    continue
                if not EVIDENCE_LABEL.search(bullet):
                    errors.append(
                        f"evidence ledger item {index} missing evidence type label: "
                        f"{path.relative_to(root)}"
                    )
                if not has_source_anchor(bullet, meta.get("reference_kind", "paper")):
                    errors.append(
                        f"evidence ledger item {index} missing source anchor: "
                        f"{path.relative_to(root)}"
                    )

    promoted = 0
    source_metadata = {
        path: frontmatter(path.read_text(encoding="utf-8"))
        for path in references
    }
    for path in notes:
        text = path.read_text(encoding="utf-8")
        meta = frontmatter(text)
        prefix = next((prefix for prefix in CURRENT_PROMOTED_TYPES if path.stem.startswith(prefix)), None)
        in_promoted_folder = any(in_domain(path, folder) for folder in ("Claims", "Evidence & Methods", "Theories", "Theories & Background", "Limitations", "Themes", "Questions"))
        if not (in_promoted_folder or prefix or meta.get("type") in CURRENT_PROMOTED_TYPES.values()):
            continue
        promoted += 1
        if current_schema:
            if prefix is None or meta.get("type") != CURRENT_PROMOTED_TYPES[prefix]:
                errors.append(f"invalid promoted note type: {path.relative_to(root)}")
            if prefix in GROUNDED_PREFIXES and meta.get("grounding_status") != "source-grounded":
                errors.append(f"invalid promoted grounding_status: {path.relative_to(root)}")
            if "status" in meta:
                errors.append(f"legacy status field is not allowed in current schema: {path.relative_to(root)}")
        source_targets = set()
        for target in LINK.findall(prose(text)):
            candidates = link_candidates(target.strip(), path, root, name_paths, alias_paths)
            if len(candidates) == 1:
                candidate = candidates[0]
                candidate_meta = frontmatter(candidate.read_text(encoding="utf-8"))
                if candidate in source_metadata or candidate_meta.get("type") == "reference-record":
                    source_targets.add(candidate)
        is_question = prefix == "Question — " or meta.get("type") == "reference-question"
        if is_question and meta.get("question_status", "open") not in {"open", "answered"}:
            errors.append(f"invalid question_status: {path.relative_to(root)}")
        # Open questions may name unread reading candidates, but answers and factual
        # evidence remain subject to the same provenance checks as promoted claims.
        open_question = is_question and meta.get("question_status", "open") == "open" \
            and not re.search(r"^## (?:Answer|Evidence)\s*$", text, re.M) \
            and not EVIDENCE_LABEL.search(prose(text))
        if open_question:
            continue
        if not source_targets:
            errors.append(f"promoted note lacks source provenance: {path.relative_to(root)}")
        for target in source_targets:
            target_meta = source_metadata.get(target, {})
            if review_status(target_meta) != "reviewed":
                errors.append(
                    f"promoted note references a non-reviewed source: "
                    f"{path.relative_to(root)} -> {target.relative_to(root)}"
                )
            if not has_source_anchor(text, target_meta.get("reference_kind", "paper")):
                errors.append(f"promoted note lacks a source anchor: {path.relative_to(root)} -> {target.relative_to(root)}")

    if expected_sources is not None and len(references) != expected_sources:
        errors.append(
            f"source count mismatch: expected {expected_sources}, found {len(references)}"
        )

    return {
        "status": "pass" if not errors else "fail",
        "schema_mode": schema_mode,
        "notes": len(notes),
        "sources": len(references),
        "expected_sources": expected_sources,
        "reference_profiles": len(profiles),
        "reviewed_sources": reviewed,
        "partial_sources": partial,
        "capture_sources": captured,
        "promoted_notes": promoted,
        "source_text_manifests": len(manifests),
        "available_source_text": sum(
            1
            for path in references
            if frontmatter(path.read_text(encoding="utf-8")).get("source_text_status") == "available"
        ),
        "warnings": warnings,
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vault", type=Path)
    parser.add_argument(
        "--expect-sources",
        type=int,
        help="fail unless the discovered Paper/Source note count matches this value",
    )
    parser.add_argument(
        "--expect-profile",
        action="store_true",
        help="fail unless one valid persisted Reference Profile is present",
    )
    parser.add_argument(
        "--scope",
        help="lint only notes under a folder with this name; links still resolve Vault-wide",
    )
    parser.add_argument(
        "--library-scope",
        help=(
            "folder whose type: reference-record notes are checked as library-tier records; "
            "also skips dot-directories, which Obsidian does not index"
        ),
    )
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()
    if args.expect_sources is not None and args.expect_sources < 0:
        parser.error("--expect-sources must be zero or greater")
    root = args.vault.expanduser().resolve()
    if not root.is_dir():
        print(f"Vault does not exist: {root}", file=sys.stderr)
        return 2
    result = check(
        root,
        expected_sources=args.expect_sources,
        expect_profile=args.expect_profile,
        scope_prefix=args.scope,
        library_scope=args.library_scope,
    )
    if args.as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            "Reference note lint: "
            f"{result['status']} (sources={result['sources']}, "
            f"reviewed={result['reviewed_sources']}, partial={result['partial_sources']}, "
            f"capture={result['capture_sources']}, promoted={result['promoted_notes']})"
        )
        for warning in result.get("warnings", []):
            print(f"- warning: {warning}")
        for error in result["errors"]:
            print(f"- {error}")
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
