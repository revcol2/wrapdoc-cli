import unittest

from wrapdoc.core import (
    Paragraph,
    WrapError,
    WrapOptions,
    split_long_line,
    wrap_paragraph,
    wrap_text,
)


class OptionsTest(unittest.TestCase):
    def test_defaults(self):
        options = WrapOptions()
        self.assertEqual(options.width, 88)
        self.assertFalse(options.break_long_words)

    def test_width_bounds(self):
        with self.assertRaises(WrapError):
            WrapOptions(width=10)
        with self.assertRaises(WrapError):
            WrapOptions(width=400)


class ParagraphWrapTest(unittest.TestCase):
    def test_greedy_fill(self):
        para = Paragraph(lines=["alpha beta gamma delta epsilon"])
        lines = wrap_paragraph(para, WrapOptions(width=20))
        self.assertEqual(lines, ["alpha beta gamma", "delta epsilon"])
        self.assertTrue(all(len(line) <= 20 for line in lines))

    def test_long_word_kept_by_default(self):
        para = Paragraph(lines=["supercalifragilistic word"])
        lines = wrap_paragraph(para, WrapOptions(width=20))
        self.assertEqual(lines[0], "supercalifragilistic")

    def test_long_word_split_on_request(self):
        options = WrapOptions(width=20, break_long_words=True)
        para = Paragraph(lines=["a" * 45])
        lines = wrap_paragraph(para, options)
        self.assertEqual([len(line) for line in lines], [20, 20, 5])

    def test_split_long_line_short_input(self):
        self.assertEqual(split_long_line("tiny", 20), ["tiny"])


class DocumentWrapTest(unittest.TestCase):
    def test_code_block_preserved(self):
        text = "Intro paragraph here.\n\n```\nkeep  this   spacing\n```\n"
        result = wrap_text(text, WrapOptions(width=30))
        self.assertIn("keep  this   spacing", result.text)
        self.assertEqual(result.stats.code_blocks, 1)

    def test_blank_line_survives_after_code(self):
        text = "```\nraw\n```\n\noutro text\n"
        result = wrap_text(text, WrapOptions(width=30))
        self.assertEqual(result.text, "```\nraw\n```\n\noutro text\n")

    def test_paragraphs_counted(self):
        text = "one two three\n\nfour five six\n"
        result = wrap_text(text, WrapOptions(width=40))
        self.assertEqual(result.stats.paragraphs, 2)
        self.assertEqual(result.stats.lines_in, 3)

    def test_blank_input(self):
        result = wrap_text("   \n")
        self.assertEqual(result.text, "")
        self.assertEqual(result.stats.paragraphs, 0)
