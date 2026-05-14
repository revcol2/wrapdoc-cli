"""Command line interface for wrapdoc."""

import argparse
import sys
from pathlib import Path

from .core import WrapError, WrapOptions, wrap_text


def build_parser():
    parser = argparse.ArgumentParser(
        prog="wrapdoc",
        description="Wrap Markdown paragraphs to a fixed width.",
    )
    parser.add_argument("path", type=Path, help="Markdown file to wrap, or - for stdin")
    parser.add_argument("--width", type=int, default=88, help="target column width (default 88)")
    parser.add_argument("--in-place", action="store_true", help="rewrite the file instead of printing")
    parser.add_argument("--check", action="store_true", help="exit 1 when the file would change")
    parser.add_argument("--break-long-words", action="store_true", help="split tokens longer than the width")
    parser.add_argument("--stats", action="store_true", help="print paragraph and code block counts to stderr")
    return parser


def read_source(path):
    if str(path) == "-":
        return sys.stdin.read()
    return path.read_text(encoding="utf-8")


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        options = WrapOptions(width=args.width, break_long_words=args.break_long_words)
    except WrapError as exc:
        print(f"wrapdoc: {exc}", file=sys.stderr)
        return 2
    source = read_source(args.path)
    result = wrap_text(source, options)
    if args.check:
        return 0 if result.text == source else 1
    if args.in_place:
        if str(args.path) == "-":
            print("wrapdoc: --in-place needs a file path", file=sys.stderr)
            return 2
        args.path.write_text(result.text, encoding="utf-8")
    else:
        sys.stdout.write(result.text)
    if args.stats:
        stats = result.stats
        print(
            f"wrapdoc: {stats.paragraphs} paragraphs, {stats.code_blocks} code blocks",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
