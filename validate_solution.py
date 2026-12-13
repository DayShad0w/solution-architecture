from pathlib import Path
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
REQUIRED = [
    "README.md",
    "Task1/transformation-plan.md",
    "Task1/appendix-target-and-cutover.md",
    "Task1/diagrams/transition-architecture.puml",
    "Task1/diagrams/transition-architecture.png",
    "Task1/diagrams/target-architecture.puml",
    "Task1/diagrams/target-architecture.png",
    "Task1/diagrams/edi-saga.puml",
    "Task1/diagrams/edi-saga.png",
    "Task2/stakeholder-matrix.md",
    "Task2/objection-handling.md",
    "Task3/kpi-dashboard.md",
    "Task3/ceo-performance-argument.md",
]

errors = []
warnings = []
for relative in REQUIRED:
    path = ROOT / relative
    if not path.is_file() or path.stat().st_size == 0:
        errors.append(f"Missing or empty required file: {relative}")

for markdown in ROOT.rglob("*.md"):
    text = markdown.read_text(encoding="utf-8")
    if re.search(r"\b(?:TODO|TBD|FIXME)\b", text, re.IGNORECASE):
        errors.append(f"Unresolved placeholder in {markdown.relative_to(ROOT)}")
    for match in re.finditer(r"!?\[[^\]]*\]\(([^)]+)\)", text):
        target = match.group(1).strip().split("#", 1)[0]
        if not target or target.startswith(("http://", "https://", "mailto:")):
            continue
        target = unquote(target)
        resolved = (markdown.parent / target).resolve()
        try:
            resolved.relative_to(ROOT)
        except ValueError:
            errors.append(f"Link leaves repository: {markdown.relative_to(ROOT)} -> {target}")
            continue
        if not resolved.exists():
            errors.append(f"Broken link: {markdown.relative_to(ROOT)} -> {target}")

    lines = text.splitlines()
    index = 0
    while index < len(lines):
        if lines[index].startswith("|") and lines[index].endswith("|"):
            expected = lines[index].count("|")
            line_number = index + 1
            while index < len(lines) and lines[index].startswith("|") and lines[index].endswith("|"):
                if lines[index].count("|") != expected:
                    errors.append(f"Inconsistent table columns: {markdown.relative_to(ROOT)}:{index + 1}")
                index += 1
            if line_number == index:
                errors.append(f"Single-row table near {markdown.relative_to(ROOT)}:{line_number}")
        else:
            index += 1

for source in ROOT.rglob("*.puml"):
    text = source.read_text(encoding="utf-8")
    if "@startuml" not in text or "@enduml" not in text:
        errors.append(f"Invalid PlantUML envelope: {source.relative_to(ROOT)}")
    target = source.with_suffix(".png")
    if target.exists():
        if not target.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
            errors.append(f"Not a PNG: {target.relative_to(ROOT)}")
        # После git clone время файлов сбрасывается, поэтому по mtime можно лишь предупредить.
        if target.stat().st_mtime < source.stat().st_mtime:
            warnings.append(f"PNG may be older than its PlantUML source (check mtime after git clone is unreliable): {target.relative_to(ROOT)}")

plan = ROOT / "Task1/transformation-plan.md"
if plan.exists():
    words = len(plan.read_text(encoding="utf-8").split())
    # Практическая проверка: ~1100 слов этого плана (с таблицами) занимают три страницы A4, 11 пт, поля 20 мм.
    if words > 1250:
        errors.append(f"Task1 is too long for the three-page constraint: {words} whitespace-delimited words")
    print(f"Task1 size: {words} whitespace-delimited words (validation limit: 1250)")

matrix = (ROOT / "Task2/stakeholder-matrix.md").read_text(encoding="utf-8")
for heading in ["Роль / стейкхолдер", "Приоритет", "Влияние на ИТ-ландшафт", "Главное опасение", "Как TO-BE закрывает требование"]:
    if heading not in matrix:
        errors.append(f"Stakeholder matrix lacks required field: {heading}")

objections = (ROOT / "Task2/objection-handling.md").read_text(encoding="utf-8")
for role in ["Техлид Fast Cargo", "Департамент ИБ", "Производственно-инфраструктурный департамент"]:
    if role not in objections:
        errors.append(f"Missing objection from: {role}")

kpi = (ROOT / "Task3/kpi-dashboard.md").read_text(encoding="utf-8")
for metric in ["99,95%", "500 тыс.", "200 RPS", "3000 RPS", "p99 ≤5 с", "dwh_visible_at", "source_commit_at"]:
    if metric not in kpi:
        errors.append(f"KPI dashboard lacks mandatory metric/formula: {metric}")

ceo = (ROOT / "Task3/ceo-performance-argument.md").read_text(encoding="utf-8")
for term in ["Performance argument", "ROI", "Payback", "Investment gates"]:
    if term not in ceo:
        errors.append(f"CEO conclusion lacks: {term}")

for warning in warnings:
    print(f"WARNING: {warning}")

if errors:
    print("VALIDATION FAILED")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)

print(f"VALIDATION PASSED: {len(REQUIRED)} required artifacts, links, tables, diagrams and mandatory content checked")
