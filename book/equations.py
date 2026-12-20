"""Recompile the trusted textbook's TeX after editing a math block."""
import json
from pathlib import Path
import re
from latex2mathml.converter import convert

book = Path(__file__).resolve().parent
expressions = {}
for source in sorted(book.glob("chapter-*/README.md")):
    for tex in re.findall(r"^\x60{3}math\n(.*?)^\x60{3}", source.read_text("utf8"), re.M | re.S):
        expressions[tex.strip()] = convert(tex.strip(), display="block")
(book / "reader/equations.json").write_text(
    json.dumps(expressions, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
