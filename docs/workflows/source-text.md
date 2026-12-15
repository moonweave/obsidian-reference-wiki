# Source-text extraction and provenance

Commands below use the skill root as their working directory. Read only
the sections that apply to the authorized task.

## Source-text layer

Keep four representations distinct:

1. the canonical PDF, web page, or Zotero item outside the Vault;
2. an optional full native-text/OCR Markdown or text derivative used as the
   LLM reading input;
3. the `Paper — …` or `Source — …` dossier that records the reviewed meaning;
4. promoted Claim, Method, Theory, Evidence, Limitation, or Theme notes.

Serialize an external local file recorded in a frontmatter location field as
a percent-encoded `file:///` URI, for example by using Python
`Path.resolve().as_uri()`. This prevents an `@` inside a cloud-storage folder
name from being misread by Obsidian as an email link. Because Markdown is not
rendered inside Properties, also render an explicit `Open canonical source`
Markdown link in the dossier body. Continue accepting legacy absolute paths
when reading existing notes; migrate only notes in the approved mutation set.
Vault-local derivative locations remain relative paths.

The derived text is not raw truth: OCR can introduce errors and parsing can
lose layout. Recommend `vault-local` when a private researcher wants Obsidian
or an agent to search and reread the full text. Render the cache with
`templates/full-text.md` under the exact approved `05 Source Text/Full Text`
path. Recommend `external` when the Vault is shared, published, or subject to
copyright/synchronization risk. A vault-local cache is a regenerable derivative,
not permission to copy the PDF, and it must not silently enter Git, Publish, or
another sharing surface.

For either storage mode, keep the derivative unchanged after extraction and
record `source_text_storage`, exact location, extraction basis, SHA-256 hash,
and page-marker convention in `Source Text Manifest — …` using
`templates/source-text-manifest.md`. Create that manifest only when the
derivative is supplied or explicitly authorized. If it is unavailable, write
`not supplied`; do not create an empty text file or summarize from its
filename. The manifest is provenance metadata, not a second knowledge dossier.

Use the standard marker `<!-- pdf-page: N -->` in a Markdown derivative when
page-level anchors are preserved. Run `python scripts/check_source_text.py
<manifest.md> --vault-root <approved-vault>` only after the exact Vault,
manifest, and derivative path are approved;
it reads the named derivative, verifies its hash, and checks the declared page
markers without modifying either file. A changed hash marks the dossier for
review; it does not authorize automatic rewriting of claims.

When the user explicitly authorizes extracting one PDF, use
`python scripts/extract_source_text.py <canonical.pdf> --output <derived.md>
--manifest <manifest.md> --vault-root <approved-vault> --source-name <name>
--reference-type <Paper|Source> --storage <vault-local|external> --basis
native-text --engine pdftotext` for the compatibility path. For a complex
scientific PDF where formulas, columns, or reading order matter, prefer
`--basis mixed --engine docling`. Docling runs locally with remote services and
external plugins disabled and no silent fallback to `pdftotext`. Formula
enrichment is an explicit high-cost option, `--docling-formula on`; leave it
off for the first layout pass. Prefer `--docling-formula-pages 2,4-6` when only
reviewed pages need equation recovery. Every Docling pass has a default
600-second limit, adjustable with `--docling-timeout-seconds`; timeout failure
writes neither final artifact. The adapter keeps the canonical PDF external,
creates ordered page markers, records canonical and derivative hashes plus extractor metadata,
and refuses existing outputs unless `--overwrite` is explicitly supplied. If
the selected engine fails or cannot preserve every page boundary, stop at an
extraction failure. Treat either derivative as parsed input that still needs
formula and reading-order review, not as source truth.

Before describing a release as parser-tested, run the repository-owned
eight-case layout corpus with `scripts/run_extraction_corpus.py`. A green
structural corpus does not accept equations, figures, or scientific claims.
Use `docs/USABILITY_TEST.md` when evaluating the workflow with another
researcher.
