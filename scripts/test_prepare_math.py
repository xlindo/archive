import unittest

from prepare_math import convert
from sync_notion import reader_body


class TechnicalMarkdownTests(unittest.TestCase):
    def test_inline_and_block_equations(self):
        self.assertEqual(convert(r"令 $x_i$ 与 $y^2$。"), r"令 \(x_i\) 与 \(y^2\)。")
        self.assertEqual(convert("$$x^2$$\n"), "$$\nx^2\n$$\n")
        block = "$$\n" + r"\begin{aligned} a &= b \\ c &= d \end{aligned}" + "\n$$\n"
        self.assertEqual(convert(block), block)

    def test_literal_dollars_and_code(self):
        text = r"\$12.50、\$13；$bits/$countdrivers 与 `$x$`"
        self.assertEqual(convert(text), text)
        text = "~~~text\n$value$\n~~~\n    $raw$\n"
        self.assertEqual(convert(text), text)

    def test_notion_to_hugo(self):
        raw = "覆盖时段：经典回顾\n\n## 要点\n\n令 $T=1$。\n\n```mermaid\nflowchart LR\n A --> B\n```"
        doc = {"markdown": raw, "truncated": False, "unknown_block_ids": []}
        self.assertEqual(convert(reader_body(doc, "AI")), raw.replace("$T=1$", r"\(T=1\)"))
