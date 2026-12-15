# Read-only answers and retrieval handoff

Commands below use the skill root as their working directory. Read only
the sections that apply to the authorized task.

## Answering from the Vault

A Vault that cannot be asked anything is an archive, not a knowledge system.
The same schema this skill writes is the schema it reads back, so answer from
the notes rather than from model memory or the web.

1. Read the notes before answering. If no reviewed note covers the question,
   say that plainly. A read-only answer stops at that evidence boundary. If
   the current task already authorizes source review and note maintenance,
   continue through [on-demand review](on-demand-review.md) before using the
   missing evidence. Do not fall back to general knowledge while sounding
   like the Vault said it.
2. Carry the anchor. Quote the recorded source locator with the value: PDF/printed
   page for papers, a section or paragraph for web sources, a clause for standards,
   or a version plus record/field for datasets. Never invent PDF pages for HTML.
3. Carry the label unchanged. `reported`, `modelled`, `calculated`, `author
   interpretation`, and `synthesis` mean different things; never promote one to
   another, and never present a modelled number as a measurement.
4. Material marked `not reviewed` or `not supplied` is not evidence. Name it as
   an unread lead instead of answering from it.
5. Prefer existing Claim, Theory, or Theme routes for cross-paper questions. If
   no route exists, read the relevant reviewed dossiers directly and label the
   comparison as a one-off `synthesis`, citing each source and preserving its
   limits. Do not imply that this synthesis is saved or approved; Answer never
   creates a graph connection.
6. Name the notes you answered from so the user can open them. The route is
   part of the answer.
7. If a `Source Text Manifest` hash no longer matches its derivative, say the
   dossier is due for review rather than quoting it as current.

Answering never edits the Vault. When an answer reveals a missing note or a
stale dossier, propose the change and wait; do not write it as a side effect of
a question.

### Indexed retrieval handoff

When the authorized Vault also feeds a question/search index, use the
[retrieval handoff checks](../NOTE_QUALITY.md#indexed-retrieval-handoff).
`reviewed` describes source review, not index coverage. A structural lint pass,
a title-search hit, or a nonzero total fact count cannot establish that every
reviewed dossier's evidence is available to questions. Inventory all reviewed
records independently, compare their labelled anchors through the active
retrieval artifacts, and test representative questions before calling that
integration ready. Keep an index failure visible without changing review
status or renaming notes to fit an adapter. Ordinary notes-only Vaults do not
need an indexing system.
