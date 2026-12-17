#!/usr/bin/env python3
"""Flag the mechanical writing rules (em-dash, banned and wordy words) in a Markdown text.

Usage: word_check.py FILE   (or - for stdin)
Prints one line per hit to stdout: L<line> W <word> -> <advice>. Exit code 1 when anything is found.
Skips fenced code blocks, inline code and link targets.
"""
import re
import sys

RULES = [
    ("—", "em-dash: use a colon, comma, parenthesis or period"),
    (r"\b(real|really|honest|honestly|genuine|genuinely|in reality)\b(?!-)", "emphasis word: state the point plainly"),
    (r"\b(simply|just|very|highly|easily|obviously)\b", "intensifier: delete it"),
    (r"\b(e\.g\.|i\.e\.|etc\.)", "use 'for example', 'that is' or 'such as'"),
    (r"\b(leverag\w*|utiliz\w*|streamlin\w*|seamless\w*|delve\w*|turn-key|baked in)\b", "corporate word: use a plain one"),
    (r"\b(align|aligned|aligning)\b", "corporate word: use 'agree'"),
    (r"\b(in order to|a number of|note that|figure out|under the hood|on the fly)\b", "wordy phrase: see writing-style.md"),
    (r"\b(whitelist|blacklist)\b", "use allowlist / blocklist"),
]
COMPILED = [(re.compile(p, re.IGNORECASE), advice) for p, advice in RULES]


def main(argv):
    text = sys.stdin.read() if argv[1:] in ([], ["-"]) else open(argv[1], encoding="utf-8").read()
    hits = check(text)
    for line_no, word, advice in hits:
        print(f"L{line_no} W {word} -> {advice}")
    return 1 if hits else 0


def check(text):
    hits = []
    for line_no, line in enumerate(prose_lines(text), start=1):
        for pattern, advice in COMPILED:
            hits += [(line_no, m.group(0), advice) for m in pattern.finditer(line)]
    return hits


def prose_lines(text):
    """Yield each line with code and link targets blanked, keeping line numbers."""
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            yield ""
            continue
        yield "" if in_fence else strip_code_and_links(line)


def strip_code_and_links(line):
    line = re.sub(r"`[^`]*`", "", line)
    return re.sub(r"\]\([^)]*\)", "]", line)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
