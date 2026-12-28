"""Convert Notion's inline math delimiters only in Hugo's disposable input tree."""
from pathlib import Path
import re
import shutil
import sys

from markdown_it import MarkdownIt

MARKDOWN = MarkdownIt("commonmark")
# Code spans win. Leave escaped currency, bare Verilog tasks and $$ blocks alone.
INLINE = re.compile(
    r"(?P<ticks>`+).*?(?P=ticks)|"
    r"(?<![\\$])\$(?![\s$])(?P<tex>[^$`\n]+?)(?<![\s\\])\$(?![$a-zA-Z0-9_])"
)


def convert(text):
    lines = text.splitlines(keepends=True)
    protected = set()
    for token in MARKDOWN.parse(text):
        if token.type in {"fence", "code_block"}:
            protected.update(range(*token.map))
    display = False
    for i, line in enumerate(lines):
        if i in protected:
            continue
        if line.strip() == "$$":
            display = not display
        elif not display and line.strip().startswith("$$") and line.strip().endswith("$$"):
            lines[i] = "$$\n" + line.strip()[2:-2] + "\n$$\n"
        elif not display and "$" in line:
            lines[i] = INLINE.sub(lambda m: m[0] if m["ticks"] else r"\(" + m["tex"] + r"\)", line)
    return "".join(lines)


if __name__ == "__main__":
    dest = Path(sys.argv[2])
    shutil.copytree(sys.argv[1], dest)
    for path in dest.glob("*.md"):
        header, body = path.read_text().split("\n---\n", 1)
        if "$" in body:
            path.write_text(header + "\n---\n" + convert(body))
