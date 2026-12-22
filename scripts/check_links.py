from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SOURCES = [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md"))]
LINKS = re.compile(
    r"!?\[[^]]+\]\(([^)]+)\)|(?:href|src)=[\"']([^\"']+)"
)
TABLE_SEPARATOR = re.compile(
    r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*$"
)
GARBAGE = re.compile(
    r"(?i)(?<![\w-])(?:P4-05|I13_1-029|D117|tierB|weak)(?![\w-])|F2:"
)
DUPLICATE_WORD = re.compile(r"(?i)\b([A-Za-zА-Яа-яЁё]{2,})\s+\1\b")
BROKEN_BULLETS = re.compile(r"^\s*[-+*]\s+.*\s{2,}[-+*]\s+\S")
VOID_TAGS = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}


def relative(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def table_cells(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line)]


def local_target(source: Path, value: str):
    value = value.strip().split()[0].strip("<>\"")
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc:
        return None
    if not parsed.path and not parsed.fragment:
        return None
    path = unquote(parsed.path)
    if not path:
        target = source
    elif path == "/":
        target = ROOT / "README.md"
    else:
        target = ROOT / path.lstrip("/") if path.startswith("/") else source.parent / path
        if target.suffix == ".html":
            target = target.with_suffix(".md")
    return target.resolve(), parsed.fragment


def explicit_anchors(path: Path) -> set[str]:
    text = path.read_text(encoding="utf-8")
    return set(re.findall(r"\{:\s*#([\w-]+)\s*\}", text)) | set(
        re.findall(r"\bid=[\"']([^\"']+)", text)
    )


class HTMLAudit(HTMLParser):
    def __init__(self, source: Path):
        super().__init__()
        self.source = source
        self.stack = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID_TAGS:
            self.stack.append((tag, self.getpos()[0]))

    def handle_endtag(self, tag):
        if tag in VOID_TAGS:
            return
        if not self.stack or self.stack[-1][0] != tag:
            opened = self.stack[-1][0] if self.stack else "nothing"
            self.errors.append(
                f"{relative(self.source)}:{self.getpos()[0]}: "
                f"closing <{tag}> while <{opened}> is open"
            )
            return
        self.stack.pop()


errors = []
checked_links = 0
table_count = 0
decision_headers = None
decision_rows = None

for source in SOURCES:
    text = source.read_text(encoding="utf-8")
    lines = text.splitlines()

    for match in GARBAGE.finditer(text):
        line = text.count("\n", 0, match.start()) + 1
        errors.append(f"{relative(source)}:{line}: garbage code {match.group(0)!r}")

    for number, line in enumerate(lines, 1):
        if line.count("|") > 24 or re.search(r"\|\s*\|\s*:?-{3}", line):
            errors.append(f"{relative(source)}:{number}: possible merged table rows")
        duplicate = DUPLICATE_WORD.search(line)
        if duplicate:
            errors.append(
                f"{relative(source)}:{number}: duplicate word {duplicate.group(0)!r}"
            )
        if BROKEN_BULLETS.search(line):
            errors.append(f"{relative(source)}:{number}: possible merged list items")

    audit = HTMLAudit(source)
    audit.feed(text)
    errors.extend(audit.errors)
    for tag, line in audit.stack:
        errors.append(f"{relative(source)}:{line}: unclosed <{tag}>")

    index = 0
    while index + 1 < len(lines):
        if not lines[index].lstrip().startswith("|") or not TABLE_SEPARATOR.fullmatch(
            lines[index + 1]
        ):
            index += 1
            continue

        table_count += 1
        headers = table_cells(lines[index])
        width = len(headers)
        if index and lines[index - 1].strip():
            errors.append(
                f"{relative(source)}:{index + 1}: no blank line before table"
            )

        end = index + 1
        rows = []
        while end < len(lines) and lines[end].lstrip().startswith("|"):
            cells = table_cells(lines[end])
            if len(cells) != width:
                errors.append(
                    f"{relative(source)}:{end + 1}: table has {len(cells)} "
                    f"columns, expected {width}"
                )
            if end > index + 1:
                rows.append((end + 1, cells))
            end += 1

        if end >= len(lines) or lines[end].strip():
            errors.append(
                f"{relative(source)}:{end + 1}: no blank line after table"
            )

        conclusion_columns = [
            position for position, header in enumerate(headers) if "Вывод" in header
        ]
        for line_number, cells in rows:
            for position in conclusion_columns:
                if position >= len(cells) or not cells[position]:
                    errors.append(
                        f"{relative(source)}:{line_number}: empty {headers[position]!r}"
                    )

        if headers[:3] == ["Статья", "Название", "Решение"]:
            if decision_rows is not None:
                errors.append("more than one decision table found")
            decision_headers = headers
            decision_rows = rows

        index = end

anchors = {source.resolve(): explicit_anchors(source) for source in SOURCES}
for source in SOURCES:
    for match in LINKS.finditer(source.read_text(encoding="utf-8")):
        value = match.group(1) or match.group(2)
        result = local_target(source, value)
        if result is None:
            continue
        target, fragment = result
        checked_links += 1
        if not target.exists():
            errors.append(f"{relative(source)}: broken link {value!r} to {relative(target)}")
            continue
        if fragment and fragment not in anchors.get(target, set()):
            errors.append(
                f"{relative(source)}: broken anchor {value!r} in {relative(target)}"
            )

if decision_headers != [
    "Статья",
    "Название",
    "Решение",
    "Вывод: что и почему",
    "Основание",
]:
    errors.append(f"decision table headers mismatch: {decision_headers}")
if decision_rows is None or len(decision_rows) != 201:
    errors.append(
        f"decision table row count is {0 if decision_rows is None else len(decision_rows)}, "
        "expected 201"
    )
decision_counts = Counter(
    cells[2] for _, cells in decision_rows or [] if len(cells) > 2
)
expected_decision_counts = {
    "упростить": 158,
    "утратить силу": 1,
    "уже исключена": 16,
    "добавить": 26,
}
if decision_counts != expected_decision_counts:
    errors.append(
        f"decision counts mismatch: {dict(decision_counts)}, "
        f"expected {expected_decision_counts}"
    )

nav = (ROOT / "_data/nav.yml").read_text(encoding="utf-8")
main, sequence = nav.split("sequence:", 1)
main_paths = re.findall(r"path:\s*([^,}]+)", main)
sequence_paths = re.findall(r"path:\s*([^,}]+)", sequence)
source_paths = {relative(path) for path in SOURCES}
if set(sequence_paths) != source_paths or len(sequence_paths) != len(source_paths):
    errors.append(
        "navigation sequence mismatch: "
        f"missing={sorted(source_paths - set(sequence_paths))}, "
        f"extra={sorted(set(sequence_paths) - source_paths)}"
    )
if not set(main_paths).issubset(source_paths):
    errors.append(f"main navigation has unknown paths: {sorted(set(main_paths) - source_paths)}")

for path, url in re.findall(r"path:\s*([^,}]+),\s*url:\s*([^,}]+)", nav):
    expected = "/" if path == "README.md" else f"/{Path(path).with_suffix('.html')}"
    if url != expected:
        errors.append(f"navigation URL mismatch: {path}: {url}, expected {expected}")

questions = (ROOT / "docs/03-paket-dlya-civilista.md").read_text(encoding="utf-8")
question_ids = re.findall(r"\{:\s*#vopros-(\d+)\s*\}", questions)
if question_ids != [str(number) for number in range(1, 16)]:
    errors.append(f"question card IDs mismatch: {question_ids}")
if questions.count("\n---\n") != 15:
    errors.append("each question must end with one separator")

site_js = (ROOT / "assets/js/site.js").read_text(encoding="utf-8")
for marker in [
    "th:nth-child(3)",
    "textContent.trim()==='Решение'",
    "x.rows.length>100",
    "t.classList.add('dec')",
    "bar.className='filters'",
    "h2[id^=\"vopros-\"]",
    "card.className='question-card'",
    "setupComments();",
    "fetch(API",
]:
    if marker not in site_js:
        errors.append(f"site.js integration marker missing: {marker}")

layout = (ROOT / "_layouts/default.html").read_text(encoding="utf-8")
for marker in [
    "sequence_cur",
    'class="pager-prev"',
    'class="pager-next"',
    "sequence[p].url",
    "sequence[nx].url",
]:
    if marker not in layout:
        errors.append(f"layout navigation marker missing: {marker}")

if errors:
    raise SystemExit("\n".join(errors))

print(f"OK: {len(SOURCES)} Markdown files")
print(f"OK: {table_count} tables with consistent columns and blank lines")
print(f"OK: {checked_links} relative links and anchors")
print(
    "OK: decision table has 201 rows, 158 simplify, 1 repeal, 16 already excluded, 26 add, "
    "and every conclusion is filled"
)
print(
    "OK: decision filters, 15 question cards, comments, menu and pager are connected"
)
