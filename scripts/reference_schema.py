"""Portable Reference record contract. Ship this module unchanged with the skill."""
import re

VERSION = 2
BASES = {
    "not-reviewed": ("none",),
    "partial": ("abstract", "sections", "supplied-excerpt"),
    "reviewed": ("sections",),
}
HEADINGS = {
    "핵심 메커니즘": ("작동 원리",),
    "주요 기여": ("핵심 발견", "핵심 연구 결과"),
    "방법론": ("실험 및 분석 방법",),
    "장점·한계": ("한계와 해석상 주의점",),
    "내 연구와의 연결": ("관련 연구와의 연결",),
}
ALIASES = {alias: key for key, names in HEADINGS.items() for alias in names}
PERSONAL = ("개인 메모", "내 메모", "Personal notes", "우리 원고에서")
ANNOTATIONS = ("Zotero Evidence", "Zotero Comments")
TRACE = "Extraction and review trace"
READER = re.compile(r"(?m)^<!-- reference-reader:v2 -->\n> \[!info\] [^\n]*\n> [^\n]*\n<!-- /reference-reader -->\n\n")


def blocks(body):
    """Offsets into original text. Ignore headings inside Markdown examples."""
    heads = []
    fence = None
    offset = 0
    for line in body.splitlines(keepends=True):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = None
        elif marker:
            fence = marker[1]
        elif line.startswith("## "):
            heads.append((line[3:].strip(), offset, offset + len(line)))
        offset += len(line)
    for i, (name, start, content) in enumerate(heads):
        yield name, start, content, heads[i + 1][1] if i + 1 < len(heads) else len(body)


def problems(meta, body):
    if meta.get("type") != "reference-record":
        return []
    errors = []
    status = meta.get("review_status")
    if meta.get("summary_basis") not in BASES.get(status, ()):
        errors.append("incompatible review_status and summary_basis")
    names = [ALIASES.get(n, n) for n, *_ in blocks(body)]
    for name in (*HEADINGS, *PERSONAL, TRACE, "Abstract"):
        if names.count(name) > 1:
            errors.append("duplicate section: " + name)
    if status == "reviewed" and meta.get("reference_kind") == "paper":
        if "Reported evidence or results" not in names or not re.search(r"(?m)^### Evidence ledger[ \t]*$", body):
            errors.append("reviewed paper requires an evidence ledger")
    if meta.get("source_text_status") == "available" and not meta.get("source_text_manifest"):
        errors.append("available derived text needs a manifest")
    return errors


def protect(before, after, *, annotations=False):
    """A generator may update its own block only. Reject lost human edits."""
    names = PERSONAL if annotations else PERSONAL + ANNOTATIONS
    def owned(text):
        return [(n, text[a:b].rstrip("\n")) for n, a, _, b in blocks(text) if n in names]
    if owned(before) != owned(after):
        raise ValueError("personal notes or Zotero annotations changed outside their owner")


def reader_body(meta, body):
    if meta.get("type") != "reference-record" or meta.get("source_subtype") == "test-fixture":
        return body
    body = READER.sub("", body, count=1)
    if "<!-- reference-reader:" in body:
        raise ValueError("reader block was edited, preserve changes before regeneration")
    parts = list(blocks(body))
    if not parts:
        return body
    lead = body[:parts[0][1]]
    names = {ALIASES.get(n, n): n for n, *_ in parts}
    status = meta.get("review_status")
    basis = meta.get("summary_basis")
    if status == "reviewed":
        label, action = "전문 검토", "근거표에서 측정값과 모델 추정을 구분하고 인용할 쪽을 확인하세요."
    elif basis == "sections":
        label, action = "본문 일부 검토", "인용할 조건이 검토한 쪽과 일치하는지 확인하세요."
    elif basis in ("abstract", "supplied-excerpt"):
        label = "초록 기반" if basis == "abstract" else "발췌문 기반"
        action = "읽을 후보를 고르는 데 사용하세요. 수치와 기작은 원문 대조가 필요합니다."
    else:
        label = "수집 · 미검토"
        action = "초록으로 관련성을 확인하세요." if "Abstract" in names else "원문에서 초록과 연구 대상을 먼저 확인하세요."
    if meta.get("record_role") == "alternate":
        label += " · 대체 기록"
        action = "대표 노트와 이 판본의 출처·쪽 번호를 구분하세요."
    choices = [("주요 기여", "발견"), ("핵심 메커니즘", "원리"), ("Abstract", "초록"),
               ("Limitations as supplied", "한계"), ("Zotero Evidence", "주석"), (TRACE, "검토 범위")]
    links = [f"[[#{names[k]}|{v}]]" for k, v in choices if k in names]
    if status == "reviewed" and "### Evidence ledger" in body:
        links.insert(0, "[[#Evidence ledger|근거표]]")
    banner = f"<!-- reference-reader:v2 -->\n> [!info] {label}\n> {action}  " + " · ".join(links) + "\n<!-- /reference-reader -->\n\n"
    # Move whole sections, retaining heading anchors and original evidence wording.
    titles, first, rest, trace, history = [], [], [], [], []
    for n, a, _, b in parts:
        dest = rest
        if n == TRACE:
            dest = trace
        elif n.startswith("Historical "):
            dest = history
        elif status == "partial" and ALIASES.get(n, n) in HEADINGS and n != "내 연구와의 연결":
            dest = first
        if dest is rest and n == meta.get("citation_key"):
            dest = titles
        dest.append(body[a:b].rstrip("\n"))
    return lead + banner + "\n\n".join(titles + first + rest + trace + history) + "\n"


def enabled(root):
    profile = root / "Reference Profile.md"
    return profile.is_file() and "\nreader_schema: 2\n" in profile.read_text(encoding="utf-8").split("\n---\n", 1)[0] + "\n"


def prepare_write(path, text, previous=None, *, annotations=False):
    if path.parent.name != "research" or not enabled(path.parent.parent):
        return text
    import yaml
    head, body = text.split("\n---\n", 1)
    meta = yaml.safe_load(head)
    if previous is not None:
        prior, original = previous.split("\n---\n", 1)
        old = yaml.safe_load(prior)
        if old.get("type") == "reference-record":
            for field in ("type", "citation_key", "status"):
                if old.get(field) != meta.get(field):
                    raise ValueError("protected field changed: " + field)
            protect(original, body, annotations=annotations)
    errors = problems(meta, body)
    if errors:
        raise ValueError(f"{path}: {errors}")
    result = reader_body(meta, body)
    protect(body, result)
    return head + "\n---\n" + result
