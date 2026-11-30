from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SOURCES = [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md"))]
LINKS = re.compile(r"(?<!!)\[[^]]+\]\(([^)]+)\)|href=[\"']([^\"']+)")


def local_target(source: Path, value: str):
    value = value.strip().split()[0].strip("<>\"")
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None
    path = unquote(parsed.path)
    target = ROOT / path.lstrip("/") if path.startswith("/") else source.parent / path
    if path == "/":
        target = ROOT / "README.md"
    elif target.suffix == ".html":
        target = target.with_suffix(".md")
    return target.resolve()


errors = []
checked = 0
for source in SOURCES:
    for match in LINKS.finditer(source.read_text(encoding="utf-8")):
        value = match.group(1) or match.group(2)
        target = local_target(source, value)
        if target is None:
            continue
        checked += 1
        if not target.exists():
            errors.append(f"{source.relative_to(ROOT)}: {value} -> {target.relative_to(ROOT)}")

nav = (ROOT / "_data/nav.yml").read_text(encoding="utf-8")
sequence = nav.split("sequence:", 1)[1]
sequence_paths = re.findall(r"path:\s*([^,}]+)", sequence)
source_paths = {str(path.relative_to(ROOT)) for path in SOURCES}
if set(sequence_paths) != source_paths:
    errors.append(
        "navigation sequence mismatch: "
        f"missing={sorted(source_paths - set(sequence_paths))}, "
        f"extra={sorted(set(sequence_paths) - source_paths)}"
    )

for path, url in re.findall(r"path:\s*([^,}]+),\s*url:\s*([^,}]+)", nav):
    expected = "/" if path == "README.md" else f"/{Path(path).with_suffix('.html')}"
    if url != expected:
        errors.append(f"navigation URL mismatch: {path}: {url}, expected {expected}")

questions = (ROOT / "docs/03-paket-dlya-civilista.md").read_text(encoding="utf-8")
question_ids = re.findall(r"\{:\s*#vopros-(\d+)\}", questions)
if question_ids != [str(number) for number in range(1, 16)]:
    errors.append(f"question card IDs mismatch: {question_ids}")
if questions.count("\n---\n") != 15:
    errors.append("each question must end with one separator")

if errors:
    raise SystemExit("\n".join(errors))
print(f"OK: {checked} local links and {len(sequence_paths)} navigation pages")
