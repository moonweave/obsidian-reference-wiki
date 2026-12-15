# Onboarding and approved Apply

Commands below use the skill root as their working directory. Read only
the sections that apply to the authorized task.

Read [the local contract](../CONTRACT.md) and
[the onboarding interview](../ONBOARDING.md) before acting. Explain the plan
in the user's language and keep Design and Apply visibly separate.


## Installation and Vault location

If Obsidian is not installed on macOS, direct the user to the official
Obsidian download page and explain that the user installs and opens the app;
the skill does not install software. Then guide `Create new vault`, propose a
location outside Zotero storage, ask the user to confirm the exact path, and
stop before creating it. A Vault is the Markdown workspace, not a copy of the
PDF library. Do not create a second Vault if the user has an authorized one.

## Entry gate

Every request that would create or change a Vault file passes through this
gate, whatever the user opened with. A dropped PDF, `이 논문 정리해줘`, a Zotero
folder, or an explicit onboarding request all arrive at the same check. Do not
treat a task-shaped opening as permission to skip it.

1. Resolve the target Vault, then look for a `Reference Profile` in it.
2. Profile found: read it, follow it, and do not ask again. State the mode you
   are applying in one line so the user can correct it, then continue with the
   request.
3. No profile: run the first-run interview below before any file is created.

The profile is the record of what the user agreed to, so onboarding happens
once per Vault rather than once per conversation. A user who has answered
already must never be asked a second time.

## First-run workflow

Ask what the user can answer now, and defer what depends on having notes. Reuse
facts they already supplied and do not re-ask them.

1. Ask one plain-language question that shows all three peer presets up front:
   `notes-only`, `searchable-library`, and `knowledge-network`. Explain them as
   reviewed Paper/Source dossiers; dossiers plus searchable full text; or both
   plus selectively promoted cross-paper knowledge. Recommend
   `searchable-library` when the user is unsure, and explain that the presets
   are cumulative capabilities rather than incompatible schemas. Never hide or
   defer `knowledge-network` merely to simplify the first choice.
2. Ask the safety facts only when the answer changes what you write. Extraction
   needs to know whether the Vault is private or shared and how far it
   synchronizes; notes only does not. Map the answer with
   `scripts/recommend_profile.py --preset ...` so the same inputs produce the
   same profile. `notes-only` maps to `paper-first`; `searchable-library` to
   `balanced`; and `knowledge-network` maps to `concept-network`.
   Preserve the legacy retrieval/full-text arguments for existing callers.
3. Confirm the execution facts: new or existing exact Vault path; first Apply
   scope (default pilot: one to three supplied sources); and the exact
   preservation/no-touch list.
4. Inspect an existing Vault only after the user names it. Report the baseline
   without treating file names as facts.
5. Return a Blueprint with the selected mode, mapped configuration and
   rationale, a persisted `Reference Profile`, complete map, note meanings,
   placement rules, labelled link rules,
   canonical-source boundary, source-text mode, first real source route,
   approved mutation set, and no-touch list.
6. Wait for approval of the exact path, Blueprint, and supplied source facts.
7. Apply only the approved folders, templates, persisted profile, and factual
   notes. Create an unread source as a capture note only when the user supplied
   its location; mark its content `not reviewed`.

## Required first path

The approved first path must be resolvable from `Reference Index` to a real
Paper or Source and then to a Claim, or explicitly stop at that reference when no claim was
supplied. Evidence, Method, Theory, and Limitation links are created only when
supplied. The default domains are `10 Sources`, `20 Claims`, `30 Evidence &
Methods`, `35 Theories`, `40 Limitations`, `50 Themes`, `60
Questions`, `90 Reading Queue`, and `_templates`; do not add research-record
domains.

Relation fields are selective: render `Claim: not provided`, `Claim affected:
not provided`, or `Theme: not provided` when the user did not supply that node.
Never manufacture a wikilink merely to make the graph look complete.

Use `Paper — {short title}` for academic articles and `Source — {name}` for
reports, web pages, standards, datasets, or other external material. Preserve
existing `Source — …` paper basenames and links; do not rename them as part of
onboarding. Set `reference_type` to the actual prefix when rendering links.
Start with the short title; on a basename collision append `— {year}`, then
append `— {first author}` only if the title and year still collide. If that
collides too, use a supplied stable citation key, Zotero item key, or DOI suffix;
otherwise stop and ask for an identifier. Never silently merge or overwrite.
