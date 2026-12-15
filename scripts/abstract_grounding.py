"""Check attribution and literal abstract quotes, never semantic entailment."""
import re


SUMMARY_HEADINGS = ("핵심 메커니즘", "주요 기여", "방법론", "장점·한계", "내 연구와의 연결")
PENDING_SUMMARY = "- [synthesis] 검증된 요약 없음. Abstract와 검토 기록을 확인할 것."
UNSUPPLIED_SUMMARY = "- [synthesis] 초록에 제공되지 않음."
PENDING_CONNECTION = "- [synthesis] AI interpretation (unverified): 검증된 연구 연결 제안 없음."
QUOTE = re.compile(r'^- \[synthesis\] .+ \| Abstract quote: "(.+)"$', re.DOTALL)


def sections(text):
    """Return real H2 sections with original offsets, excluding fenced examples."""
    masked = []
    fence = None
    for line in text.splitlines(keepends=True):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line.rstrip("\n"))
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            masked.append(re.sub(r"[^\n]", " ", line))
        elif marker:
            fence = marker[1]
            masked.append(re.sub(r"[^\n]", " ", line))
        else:
            masked.append(line)
    heads = list(re.finditer(r"^## ([^\n]+)\n?", "".join(masked), re.MULTILINE))
    for head, end in zip(heads, [h.start() for h in heads[1:]] + [len(text)]):
        yield head[1].strip(), head.start(), head.end(), end


def summary_units(content):
    """Keep wrapped bullets together so trailing prose cannot evade the check."""
    return [part.strip() for part in re.split(r"(?m)(?=^[-*] )", content) if part.strip()]


def unit_issue(heading, unit, abstract):
    stripped = re.sub(r"<!--.*?-->", "", unit, flags=re.DOTALL).strip()
    if not stripped or stripped == "---":
        return None
    if heading == "내 연구와의 연결":
        if not stripped.startswith("- [synthesis] AI interpretation (unverified): "):
            return "research interpretation must be labelled unverified"
        return None
    if stripped in {PENDING_SUMMARY, UNSUPPLIED_SUMMARY}:
        return None
    match = QUOTE.fullmatch(stripped)
    if not match or not match[1].strip():
        return "abstract summary needs a synthesis label and supporting quote"
    if " ".join(match[1].split()) not in " ".join(abstract.split()):
        return "summary quote is not present in the recorded abstract"
    return None


def summary_issues(text, *, check_quotes=True):
    spans = list(sections(text))
    abstract = next((text[start:end].strip() for name, _, start, end in spans if name == "Abstract"), "")
    issues = []
    seen = set()
    pending = 0
    for name, _, start, end in spans:
        if name in SUMMARY_HEADINGS:
            if name in seen:
                issues.append((name, "duplicate summary heading"))
            seen.add(name)
            units = summary_units(text[start:end])
            if not units:
                issues.append((name, "empty summary section"))
            if len(units) != len(set(units)):
                issues.append((name, "duplicate summary bullet"))
            for unit in units:
                if unit in {PENDING_SUMMARY, UNSUPPLIED_SUMMARY, PENDING_CONNECTION}:
                    pending += 1
                    if pending > 1:
                        issues.append((name, "repeated missing-evidence markers"))
                if not check_quotes:
                    if unit == UNSUPPLIED_SUMMARY:
                        issues.append((name, "omit unsupported section markers"))
                    continue
                issue = unit_issue(name, unit, abstract)
                if issue:
                    issues.append((name, issue))
    return issues
