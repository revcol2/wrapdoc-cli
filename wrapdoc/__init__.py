"""wrapdoc reflows Markdown prose while leaving fenced code blocks alone."""

from .core import (
    WrapError,
    WrapOptions,
    WrapResult,
    WrapStats,
    wrap_text,
)

__all__ = [
    "WrapError",
    "WrapOptions",
    "WrapResult",
    "WrapStats",
    "wrap_text",
]

__version__ = "0.1.0"
