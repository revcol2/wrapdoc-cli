# wrapdoc-cli

`wrapdoc` reflows Markdown prose to a fixed column width and copies fenced code
blocks through unchanged. It suits long notes such as an nginx access-log
postmortem that get edited at different terminal sizes.

```sh
python -m wrapdoc.cli notes.md --width 88
```

Pass `--check` to fail instead of printing, or `--in-place` to rewrite the file.
`--check` exits 1 when the file would change and 2 when the options are invalid.
Tests run with `python -m unittest discover -s tests`.

Known limits: width must be between 20 and 200, and tokens longer than the
width are left intact unless `--break-long-words` is given.
