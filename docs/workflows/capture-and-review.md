# Source capture, review and library handoff

Commands below use the skill root as their working directory. Read only
the sections that apply to the authorized task.

## Method and theory boundary

`Method` in Reference means a method described or used by a paper: its purpose,
source-reported procedure, assumptions, and stated boundary. It is not the
user's own experimental protocol; Research owns that record. `Theory` means a
source-grounded background mechanism, model, or conceptual framework that is
reused across claims. Do not turn a paper's background discussion into a
scientific fact beyond what the supplied source supports.

## Reference-record capture and selective promotion

Create one literature record per source: a Paper note for an article or a
Source note for other external material. Use “논문 노트 / 자료 노트” in Korean
explanations; `reference-record` is their shared internal type. Keep the paper-specific
abstract or scope, method as used by that paper, background theory, reported
evidence or results, and supplied limitations together in that literature record.

Promote a Claim, Method, Theory, Evidence, or Limitation to its own note only
when it is reused across sources, answers an active literature question, needs
independent links or revision, or has a distinct provenance boundary. A
promoted note is a concise reusable index with a link back to the Source; it is
not a second copy of the paper's full discussion. If none of those conditions
hold, keep the detail in the literature record.

Open Question notes may precede reading and link unread candidates; they are
not promoted evidence. `question_status` defaults to `open` for existing notes.
An `answered` question, an Answer/Evidence section, or labelled factual results
requires reviewed supporting records and type-appropriate anchors. Questions
without candidates may remain open; never manufacture a source link.

## Reading and note-quality workflow

The LLM may draft and populate Markdown only after the user supplies or
authorizes the source or derived text. This skill is not an automatic
PDF-ingestion or OCR pipeline. Use `source-capture.md` for an unread source; it
records only the canonical location, capture reason, and next action. When a
derived text artifact exists, read it together with the source's page/section
map, then write the dossier; never treat the full parse itself as a reviewed
claim.

For a reviewed source, record the text basis (`native-text`, `OCR`, `mixed`, or
`supplied-excerpt`) and read in passes: paper map; method, measurements,
controls, and theory/model; results with figures/tables; then conclusion and
limitations. Preserve page/section/figure anchors, units, conditions, and
comparisons. Label each important item as `reported`, `modelled`, `calculated`,
`author interpretation`, or `synthesis`. Use `not supplied` or `not reviewed`
when the paper does not support a detail. Do not promote a node until the
Source dossier has a review trace and the relevant provenance fields.

Before handoff, run the product-local read-only lint with `REFERENCE_SCHEMA_MODE=current python
scripts/check_notes.py <approved-vault> --expect-sources <approved-count>
--expect-profile`.
It checks Paper/Source count, source-text status and manifest metadata,
text-basis enum, substantive required dossier sections, per-result
evidence-ledger anchors and labels, promoted-note provenance and reviewed-source
status (open Question reading candidates are exempt), unresolved placeholders, duplicate
basenames, filename-mirroring headings, and resolving wikilinks; it never
edits the Vault. Run `check_source_text.py` separately with the approved
`--vault-root` when the approved derived artifact itself must be hash-verified.
The expected count comes from the approved Blueprint. A bare lint run without
`--expect-sources` is exploratory only and is not handoff evidence.

When visually reviewing an Obsidian Graph, exclude `_templates` with the
version's graph filter when available (for example, `-path:_templates`). If
that UI does not expose a filter, use Backlinks/Outgoing links or the file list
for the factual review. Template Markdown can otherwise appear as
`{claim_name}`-style graph nodes; those are not research records, and the skill
does not edit `.obsidian` automatically to hide them.

## Library tier for an existing corpus

For an authorized library-wide baseline followed by selective source review,
use [on-demand review](on-demand-review.md). It preserves the existing
read-only Answer boundary and reviewed-source gate; it does not require
library-wide full-text rewriting.

A large existing paper corpus joins the schema in place rather than by
migration. Each note keeps its basename, folder, and any legacy `status` field
that other tools read, and gains `type: reference-record`, `review_status`,
`summary_basis`, `reviewed_scope`, `unreviewed_scope`, `canonical_location`,
and source-text fields, plus an `## Extraction and review trace` section.

- `not-reviewed` + `summary_basis: none`: metadata and author abstract only.
- `partial` + `summary_basis: abstract` (or `supplied-excerpt`, `sections`): any
  generated summary is labelled `synthesis` of that excerpt, never a reading of
  the full text.
- `reviewed`: the full dossier contract above, with type-appropriate source anchors and
  evidence labels. Promote nodes only from these.

Whatever regenerates a summary must update these labels in the same write.
Check with `python scripts/check_notes.py <vault> --scope <top folder>
--library-scope <corpus folder> --expect-sources <labelled count>
--expect-profile`. Label a pilot first and roll out only after it passes.

## Existing Vault and handoff

For a mixed Vault, the baseline ledger must use exactly `keep in place`, `link
from a new note`, or `move later only with separate approval`. Do not perform a
bulk migration under a first-link approval. Before handoff, resolve every
outgoing link, confirm canonical locations remain external, report unreviewed
material, and list `.obsidian`, existing notes, source files, and plugins that
were untouched.

Propose `Reference Index`, `Reference Profile`, `Sources` or an equivalent existing `Papers` domain, `Claims`, `Evidence & Methods`, `Theories`, `Limitations`, `Themes`, `Questions`, `Reading Queue`, and `_templates`. A first route uses real links: `[[Reference Index]] -> [[Reference Profile]]` and `[[Reference Index]] -> [[Paper — …]]` for an academic article or `[[Source — …]]` for other material, then adds a Claim or promoted node only when the reference supports it. Create factual records only from supplied content or explicitly authorized reading; record canonical locations, never copies. Existing Vaults receive a read-only `keep in place` / `link from a new note` / `move later only with separate approval` ledger. Verify every wikilink resolves and report provenance, next action, and untouched material.

### Link-validation regression

The checker resolves explicit Vault-relative or note-relative paths before
basename/alias lookup. Bare duplicate basenames and duplicate aliases remain
ambiguous. Existing library basenames are valid Source Text manifest targets;
no rename to `Paper — …` is required. Run
`python scripts/test_check_notes_links.py` plus `python scripts/smoke_release.py`
after changing this contract.

### Structural checks in an existing library

The checker excludes both `templates/` and `_templates/` from factual-note
validation. Code spans and fenced examples are not live wikilinks, headings,
or unfinished prose; TeX dollar-delimited math is not a template placeholder.
Unresolved variables in prose or filenames still fail.

In `--library-scope` mode, duplicate basenames belonging only to legacy notes
outside Reference ownership are reported as warnings. Reference-owned
collisions and every ambiguous live wikilink still fail. New-Vault mode keeps
all basename collisions as errors. Report warnings explicitly; do not call a
legacy warning a repaired file. Renaming existing notes needs explicit user
scope and a target-by-target incoming-link audit.

Run `python scripts/test_check_notes_structure.py` as well as the link
regressions and release smoke after changing structural checks. Also run `python scripts/test_reference_contract.py`
and `python scripts/test_skill_packages.py` for source locators, Question semantics,
resolved-file provenance, and both installed skill names.


### Keep structural repairs stable under producers

After an authorized structural repair, trace the current ingest, sync, tag,
concept, index, and template writers; historical plans are not active producer
code. Preserve approved tag namespaces rather than reviving an old exporter.
Preflight a new note's basename against existing factual notes before writing;
a collision must not silently merge or rename either note.

Replay the actual create and metadata-merge commands in a disposable fixture
with a repaired note, a namespaced tag index, and a rendered template. Check
that title levels, note paths, live link targets, user body, reading/review
status, and provenance survive. Template directories must stay out of factual
indexes even when their rendered YAML is valid. Test another merge after any
initial metadata fill; it should stabilize. Prefer the producer's preserve-body
merge mode; an explicit overwrite is a replacement operation and is not
preservation evidence. A static checker pass alone cannot prove this behavior.
