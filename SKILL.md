---
name: obsidian-reference-wiki
description: Design, onboard, or extend an Obsidian reference Vault for papers, Zotero, citations, claims, evidence, and limitations, and answer questions with the recorded source locator and evidence label. Not for research records or combined workspaces.
---

# Obsidian Reference Wiki

User-facing description: 원문 근거를 남기는 문헌 지식 위키. The legacy
invocation `obsidian-research-wiki-reference` remains supported through the
standalone compatibility package; see [installation](docs/INSTALLATION.md) and
[the note terminology](docs/TERMINOLOGY.md).

Onboard into a complete external-knowledge architecture, never a shallow starter. Design mode reads only user-authorized paths. Apply requires exact Vault path and Blueprint approval; it never changes `.obsidian`, installs plugins, copies PDFs/Zotero files, or moves existing notes. A full parsed/OCR text file is a derived reading input, not a replacement for the canonical source or a knowledge note.

## Reader-managed libraries

When the profile sets `reader_schema: 2`, follow [the reader contract](docs/NOTE_QUALITY.md#reader-schema-2) for every create or update. Check identity and the original passage before changing evidence. Leave personal text, reading status and the annotation owner's blocks intact. Run the host layout and search checks. A lookup alone never starts a rewrite.

## Choose the current task

Read [the local contract](docs/CONTRACT.md) before acting, then the applicable
workflow. Keep Design and Apply separate and explain the plan in the user's
language. A request may span modes; continue within its already approved scope.

- **First use, a new Vault, structure or approved Apply:**
  [onboarding](docs/workflows/onboarding.md) covers the persisted profile,
  interview, presets, Blueprint, first route and exact mutation set.
- **Questions about stored sources:**
  [answering](docs/workflows/answering.md) covers read-only answers, source
  locators, unchanged evidence labels, one-off synthesis and indexed retrieval.
- **Authorized full-text extraction or manifest verification:**
  [source text](docs/workflows/source-text.md) covers canonical/derived layers,
  storage, PDF/OCR tools, hashes, page maps, overwrite and timeout boundaries.
- **Capture, dossier writing, promotion, existing-library repair or handoff:**
  [capture and review](docs/workflows/capture-and-review.md) covers supplied
  evidence, note types, selective promotion, product-local lint and producer
  preservation checks. Read it before calling an Apply or repair complete.
- **An existing library with review only when needed:**
  [on-demand review](docs/workflows/on-demand-review.md) separates the
  library-wide identity/metadata baseline from authorized source review at
  factual use. A page open alone is not an update trigger.
  Apply the [capture and refresh checks](docs/workflows/on-demand-review.md#repeatable-capture-and-refresh)
  to new notes and updates, including producer changes. Preserve evidence and
  omit unsupported sections.

For first-run work, show `notes-only`, `searchable-library`, and
`knowledge-network` as peer capabilities. Never hide or
defer `knowledge-network`. Reuse the user's choices and the persisted `Reference Profile`;
do not repeat the interview when that authority already exists.

## Target preflight

Before treating a path as a Reference Vault, classify the exact target:

- A valid `Reference Profile` is the persisted onboarding authority; read and
  follow it.
- If no profile exists but the path already contains Markdown, `wiki/`,
  `.graph_index/`, `PRIVATE_VAULT_MANIFEST.json`, `Research Index`,
  `Workspace Index`, or `00 Company/Company.md`, classify it as `existing but
  unprofiled` or another system. Run a read-only baseline and Blueprint only;
  do not Apply or describe it as Reference-ready.
- Filenames, citation keys, paper counts, and a large corpus do not establish
  ownership.
- A legacy or private `research-wiki` corpus remains an external existing
  corpus until an explicit Reference Blueprint names its scope and preservation
  set.

A question is not a mutation. When the user asks what a stored paper said
rather than asking for structure, skip the interview and answer under
[the answering workflow](docs/workflows/answering.md).

## Shared permission and evidence boundaries

Apply requires the exact Vault, approved Blueprint, source facts and no-touch
set. An existing profile carries the agreed mode; follow it without re-asking.
Read-only questions never edit the Vault or create graph connections. Report
missing or stale evidence without silently repairing notes. Only supplied or
authorized source content supports factual writing; filenames and full parses
alone do not establish reviewed knowledge.

Keep canonical sources external, derivatives distinct, and source locators,
evidence labels, conditions and limits attached to each result. Never promote
modelled output into measured fact or unread material into evidence. Preserve
existing names, links, source files, `.obsidian` and authorization boundaries.
Do not install tools/plugins, copy PDFs/Zotero storage, migrate or rename notes
without the corresponding scope. Structural checks are not source truth,
reader acceptance or full index coverage. Report what was and was not checked.

For abstract-only drafting or correcting generated summaries, apply
[the source/interpretation boundary](docs/NOTE_QUALITY.md#source-statements-and-ai-interpretation).
Keep supporting excerpts, author interpretation and unverified AI ideas distinct;
headings or genuine quotes alone do not establish scientific support.
