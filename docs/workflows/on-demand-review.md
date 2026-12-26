# Maintain the library now, review sources when used

Use this workflow when the user authorizes an existing-library maintenance
task with selective source review. Keep the approved Vault's Reference Profile
as the authority for cadence and preservation boundaries.

## Library-wide baseline

Inventory every reference record without rewriting scientific content. Check
source identity, existing canonical location, citation metadata, review status,
reviewed and unread scopes, and the next useful review action. Fill missing
bibliographic fields only from supplied source metadata. Preserve corrected
values and report conflicts instead of inferring them from filenames.

For duplicate records, choose a representative reading record from explicit
identity evidence such as the supplied DOI and Zotero item. Preserve alternate
records, annotations, reading history, filenames, and PDF versions. A
representative note is a navigation choice, not proof that two PDFs are the
same version. Record the relationship in both records and keep source locations
distinct. Do not create alias chains or choose a representative by timestamp.

Keep a linked Reading Queue for active literature questions and unresolved
records. The record itself remains authoritative; a queue is a dated review
aid, never evidence that an unread paper supports a claim.

## Review trigger

- Finding a note or selecting a paper to read uses metadata and the captured
  abstract. It does not require rewriting or promoting that note.
- A task that requires a numerical value, mechanism, comparison, limitation or
  manuscript citation must check the relevant source passage before using it.
  Reuse a current reviewed dossier when it already supports the exact claim.
- When the current task already authorizes source review and note maintenance,
  continue that work without asking for the same permission again. Otherwise a
  read-only question stays read-only: report missing evidence and its boundary.

This cadence does not authorize background OCR, paid library-wide regeneration,
bulk renames, deletion, or writes caused merely by opening a note. It does not
change the reviewed-source gate for factual Vault answers or promoted nodes.

## Bounded update after authorized reading

1. Resolve the representative record and retain the actual source/version used.
   Read the note's recorded review scope and the approved source location.
2. Check the required PDF pages/figures/tables or equivalent source locators.
   Preserve quantities, units, conditions, timing, model assumptions and the
   difference between measurement and inference. Do not repair an unsupported
   claim by appending a merely related quotation.
3. Update only the checked passage and its review trace in the existing record.
   Keep a section-only check `partial` with `summary_basis: sections`; identify
   the checked pages and what remains unread. Preserve superseded prose as
   historical material, distinct from current evidence and fact extraction.
4. Make a `reviewed` dossier only after the full dossier workflow is complete.
   Frequent use or a manuscript citation can justify that work; neither is
   itself proof of review. Keep personal reading status unchanged.
5. Update the Reading Queue entry and declared index consumers when they are
   in scope. Check source hashes before writing and preserve unrelated facts,
   vectors, annotations and source files. Verify the exact finding is retrievable
   before declaring an indexed handoff complete.

Revisit a checked passage when the question needs a new condition or unread
section, a source/derivative hash changes, or conflicting evidence appears.
Do not repeat a full review merely because another agent opens the same note.

## Repeatable capture and refresh

1. Resolve the citation key, source item and DOI before creating a file. Check
   for a renamed key and an explicit representative or alternate. A DOI match
   can identify several versions. Stop the conflicting item, keep the existing
   file, and report the candidate for source comparison. Keep supplements,
   books, chapters, manuals and standards distinct when the metadata identifies them.
2. For a capture, omit empty PDF paths and absent Abstract sections. Record
   metadata-only scope when an abstract is missing. A later supplied abstract
   can fill an empty capture without changing reading or review status. Keep
   the earlier provenance. Preserve annotations, review traces, aliases, page
   anchors and existing abstracts used for evidence during metadata refresh.
3. On an authorized review, write only sections supported by the passage.
   Omit empty headings, repeated bullets and repeated missing-evidence markers.
   Keep a single scope statement for open questions. Separate measured values
   from model predictions and include the conditions and locator for each.
   Preserve superseded wording under Historical, outside active evidence.
4. Check the touched record and its links. Use qualified paths for ambiguous
   concept and tag names. Treat generated tag membership as navigation only.
   Re-run the library check with the actual source count and repeat the import
   on a copy when changing a producer. A second import of identical input
   should leave source notes unchanged. A literal quote match still needs a
   human or agent check of what the passage supports.

## Reuse an existing decision

For reader_schema 2 follow [the reader contract](../NOTE_QUALITY.md#reader-schema-2).
Look for an existing question, method or claim before writing. Verify numbers
against the original page, figure or table. Keep a comparison only if it adds
conditions, a reproducible calculation, an unresolved conflict or a reason to
reject a hypothesis. Include units, inputs, assumptions and a return link.
When the original passage answers a one-off question, return its locator and
avoid copying a second summary. Distinguish calculated values from reported
measurements. Keep personal comments out of evidence extraction.
