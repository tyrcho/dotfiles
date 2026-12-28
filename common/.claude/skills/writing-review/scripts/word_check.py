#!/usr/bin/env python3
"""Flag the mechanical writing rules (em-dash, banned and wordy words) in a Markdown text.

Usage: word_check.py [--lang en|fr] FILE   (or - for stdin; the default language is en)
Prints one line per hit to stdout: L<line> W <word> -> <advice>. Exit code 1 when anything is found.
Skips fenced code blocks, inline code and link targets.
"""
import argparse
import re
import sys
import unicodedata

EN_RULES = [
    ("—", "em-dash: use a colon, comma, parenthesis or period"),
    (r"\b(real|really|honest|honestly|genuine|genuinely|in reality)\b(?!-)", "emphasis word: state the point plainly"),
    (r"\b(simply|just|very|highly|easily|obviously)\b", "intensifier: delete it"),
    (r"\b(e\.g\.|i\.e\.|etc\.)", "use 'for example', 'that is' or 'such as'"),
    (r"\b(leverag\w*|utiliz\w*|streamlin\w*|seamless\w*|delve\w*|turn-key|baked in)\b", "corporate word: use a plain one"),
    (r"\b(align|aligned|aligning)\b", "corporate word: use 'agree'"),
    (r"\b(in order to|a number of|note that|figure out|under the hood|on the fly)\b", "wordy phrase: see writing-style.md"),
    (r"\b(whitelist|blacklist)\b", "use allowlist / blocklist"),
]
FR_RULES = [
    ("—", "tiret cadratin : mettre deux-points, une virgule, des parenthèses ou un point"),
    (r"\b(vraiment|réellement|véritable(ment|s)?|honnêtement|sincèrement|authentiques?|en réalité)\b", "mot d'insistance : dire le fait sans lui"),
    (r"\b(simplement|juste|très|extrêmement|hautement|facilement|évidemment)\b", "intensif : le supprimer"),
    (r"\betc\.|\bp\. ex\.|\bc\.-à-d\.", "écrire « par exemple », « c'est-à-dire » ou « comme »"),
    (r"\b(impact(er|e|ent|é|ée|és|ées)|finalis\w+|optimis\w+|capitaliser|synergies?|incontournables?|crucia(l|le|les|ux))\b", "mot d'entreprise : prendre un mot simple"),
    (r"\b(afin d(e|')|dans le but d(e|')|un certain nombre d(e|')|au niveau d(e|u|es)|en termes d(e|')|au sein d(e|u|es)|(il est|il faut|à) noter que|il convient d(e|'))", "formule lourde : voir la liste de SKILL.md"),
    (r"\b(listes? (blanche|noire)s?)\b", "écrire « liste d'autorisation » ou « liste de blocage »"),
    (r"\b(est|sont|était|étaient|sera|seront|été|être|soit|soient)( \w+)? \w+(é|i|is|it|u)e?s? par\b", "forme passive : prendre comme sujet celui qui agit"),
]
RULES = {"en": EN_RULES, "fr": FR_RULES}


def main():
    parser = argparse.ArgumentParser(description="Flag the mechanical writing rules in a Markdown text.")
    parser.add_argument("--lang", choices=sorted(RULES), default="en")
    parser.add_argument("file", nargs="?", default="-")
    args = parser.parse_args()
    text = sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8").read()
    hits = check(text, args.lang)
    for line_no, word, advice in hits:
        print(f"L{line_no} W {word} -> {advice}")
    return 1 if hits else 0


def check(text, lang):
    rules = [(re.compile(pattern, re.IGNORECASE), advice) for pattern, advice in RULES[lang]]
    hits = []
    for line_no, line in enumerate(prose_lines(normalize(text)), start=1):
        for pattern, advice in rules:
            hits += [(line_no, m.group(0), advice) for m in pattern.finditer(line)]
    return hits


def normalize(text):
    """Compose accents and straighten apostrophes, so one pattern matches both spellings."""
    return unicodedata.normalize("NFC", text).replace("’", "'")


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
    sys.exit(main())
