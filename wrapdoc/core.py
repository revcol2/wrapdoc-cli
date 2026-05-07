"""Core wrapping model and greedy paragraph layout for wrapdoc.

Prose paragraphs are re-flowed to the requested column width while fenced
code blocks are copied through byte for byte.
"""

from dataclasses import dataclass, field

FENCE = "```"
MIN_WIDTH = 20
MAX_WIDTH = 200


class WrapError(ValueError):
    """Raised when wrap options are outside the supported range."""


@dataclass(frozen=True)
class WrapOptions:
    """User facing knobs for a single wrapping pass."""

    width: int = 88
    break_long_words: bool = False

    def __post_init__(self):
        if not MIN_WIDTH <= self.width <= MAX_WIDTH:
            raise WrapError(f"width must be between {MIN_WIDTH} and {MAX_WIDTH}")


@dataclass
class Paragraph:
    """A prose paragraph assembled from consecutive source lines."""

    lines: list[str] = field(default_factory=list)

    def text(self):
        return " ".join(line.strip() for line in self.lines)

    def words(self):
        return self.text().split()


@dataclass
class WrapStats:
    """Counters gathered while wrapping one document."""

    paragraphs: int = 0
    code_blocks: int = 0
    lines_in: int = 0
    lines_out: int = 0


@dataclass
class WrapResult:
    """Wrapped document text plus the counters for that pass."""

    text: str
    stats: WrapStats = field(default_factory=WrapStats)


def split_long_line(line, width):
    """Cut one over-long token into chunks of at most width characters."""
    if len(line) <= width:
        return [line]
    return [line[start:start + width] for start in range(0, len(line), width)]


def wrap_paragraph(paragraph, options):
    """Greedy wrap a single paragraph into lines no longer than the width."""
    words = paragraph.words()
    if not words:
        return []
    lines = []
    current = words[0]
    for word in words[1:]:
        candidate = f"{current} {word}"
        if len(candidate) <= options.width:
            current = candidate
            continue
        lines.append(current)
        current = word
    lines.append(current)
    if options.break_long_words:
        return [piece for line in lines for piece in split_long_line(line, options.width)]
    return lines


def wrap_text(text, options=None):
    """Reflow the prose in text, leaving fenced code blocks untouched."""
    options = options or WrapOptions()
    stats = WrapStats(lines_in=len(text.splitlines()))
    if not text.strip():
        return WrapResult(text="", stats=stats)
    output = []
    paragraph = Paragraph()
    in_code = False

    def flush():
        nonlocal paragraph
        if paragraph.lines:
            output.extend(wrap_paragraph(paragraph, options))
            stats.paragraphs += 1
            paragraph = Paragraph()

    for line in text.splitlines():
        stripped = line.strip()
        if in_code:
            output.append(line)
            if stripped.startswith(FENCE):
                in_code = False
                stats.code_blocks += 1
            continue
        if stripped.startswith(FENCE):
            flush()
            output.append(line)
            in_code = True
            continue
        if not stripped:
            flush()
            if output and output[-1] != "":
                output.append("")
            continue
        paragraph.lines.append(line)
    flush()
    while output and output[-1] == "":
        output.pop()
    body = "\n".join(output)
    if text.endswith("\n"):
        body += "\n"
    stats.lines_out = len(body.splitlines())
    return WrapResult(text=body, stats=stats)
