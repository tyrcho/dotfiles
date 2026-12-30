#!/usr/bin/env python3
"""Lint mermaid diagrams embedded in markdown files.

Usage: mermaid-lint.py <file> [file...]
Exits 1 when violations are found, 0 otherwise.
Output: file:line: [rule] message
"""
import re
import sys
import logging

logging.basicConfig(level=logging.WARNING, format="%(message)s", stream=sys.stderr)

# Special chars that break mermaid when unquoted inside labels
_SPECIAL = re.compile(r'[(){|}]|,')
# Literal \n (backslash + n) inside a mermaid block line
_BACKSLASH_N = re.compile(r'\\n')
# Arrow syntax: src --> dst, src -- text --> dst, src -.-> dst, etc.
_ARROW = re.compile(r'([\w-]+)\s*(?:-->|--[^-].*?-->|==+>|-\.->|~~>)\s*(?:\|[^|]*\|\s*)?([\w-]+)')
# Inline label definition on a node: nodeId[...] nodeId(...) nodeId{...} nodeId((...)) nodeId[/"..."/]
_NODE_DEF = re.compile(r'^[ \t]*([\w-]+)\s*[\[({]')
# Keywords that look like node IDs but are not
_KEYWORDS = frozenset({
    'end', 'style', 'classDef', 'class', 'click', 'linkStyle',
    'direction', 'subgraph', 'graph', 'flowchart', 'sequenceDiagram',
    'stateDiagram', 'erDiagram', 'gantt', 'pie', 'gitGraph',
    'mindmap', 'timeline', 'xychart', 'block', 'architecture',
})
# Diagram types that use node-arrow syntax
_FLOWCHART_TYPES = ('flowchart', 'graph')


def extract_mermaid_blocks(lines):
    """Yield (start_lineno, [(lineno, text), ...]) for each ```mermaid block."""
    in_block = False
    start = 0
    block = []
    for i, line in enumerate(lines, 1):
        if not in_block and re.match(r'^```mermaid\s*$', line):
            in_block, start, block = True, i, []
        elif in_block and re.match(r'^```\s*$', line):
            yield start, block
            in_block = False
        elif in_block:
            block.append((i, line))


def _block_type(block_lines):
    """Return the diagram type keyword (first word of first non-empty line)."""
    for _, line in block_lines:
        stripped = line.strip()
        if stripped:
            return stripped.split()[0]
    return ''


def _is_comment(line):
    return line.strip().startswith('%%')


def check_backslash_n(filename, block_lines):
    """Flag literal \\n in labels -- should be <br/>."""
    violations = []
    for lineno, line in block_lines:
        if _is_comment(line):
            continue
        if _BACKSLASH_N.search(line):
            violations.append((filename, lineno, 'mermaid-newline',
                r'literal \n in label: use <br/> instead (\n renders as literal text on GitHub)'))
    return violations


def check_unquoted_special_chars(filename, block_lines):
    """Flag labels with special chars that are not wrapped in quotes."""
    violations = []
    # Match unquoted bracket content: [not-quoted], (not-quoted), {not-quoted}
    # Quoted variants look like ["..."] or ['...']
    unquoted = re.compile(r'''(?x)
        \[ (?!["\']) ([^\]"']+) \]   # [label] — not starting with quote
      | \( (?!["\']) ([^)"']+) \)   # (label)
      | \{ (?!["\']) ([^}"']+) \}   # {label}
    ''')
    for lineno, line in block_lines:
        if _is_comment(line):
            continue
        for m in unquoted.finditer(line):
            label = next(g for g in m.groups() if g is not None)
            if _SPECIAL.search(label):
                short = label[:50].replace('\n', ' ')
                violations.append((filename, lineno, 'mermaid-unquoted-label',
                    f'label with special chars must be quoted: use ["..."]: {short}'))
    return violations


def collect_node_ids(block_lines):
    """Return the set of node IDs explicitly defined in the block.

    Scans the whole line to catch mid-line definitions like `A --> B[Label]`.
    """
    ids = set()
    subgraph_re = re.compile(r'^\s*subgraph\s+([\w-]+)')
    # Match nodeId followed by an opening bracket anywhere in the line
    inline_def_re = re.compile(r'([\w-]+)\s*[\[({]')
    for _, line in block_lines:
        if _is_comment(line):
            continue
        m = subgraph_re.match(line)
        if m:
            ids.add(m.group(1))
        for m2 in inline_def_re.finditer(line):
            nid = m2.group(1)
            if nid not in _KEYWORDS:
                ids.add(nid)
    return ids


def check_broken_arrow_targets(filename, block_lines):
    """Flag arrows referencing node IDs that are never defined in the block."""
    dtype = _block_type(block_lines)
    if not any(dtype.startswith(t) for t in _FLOWCHART_TYPES):
        return []

    defined = collect_node_ids(block_lines)
    if not defined:
        return []  # nothing to validate against

    violations = []
    for lineno, line in block_lines:
        if _is_comment(line):
            continue
        # Strip inline label definitions ([label], (label), {label}) so the
        # arrow regex can see bare node IDs like X in `X[Source] --> ghost`.
        bare = re.sub(r'\[[^\]]*\]|\([^)]*\)|\{[^}]*\}', '', line)
        for m in _ARROW.finditer(bare):
            for nid in (m.group(1), m.group(2)):
                if nid not in _KEYWORDS and nid not in defined:
                    violations.append((filename, lineno, 'mermaid-undefined-node',
                        f'node "{nid}" used in arrow but never defined in this diagram'))
    return violations


def lint_file(path):
    try:
        with open(path, encoding='utf-8') as f:
            lines = f.read().splitlines()
    except OSError as e:
        print(f"error: cannot read {path}: {e}", file=sys.stderr)
        return []

    violations = []
    for _start, block_lines in extract_mermaid_blocks(lines):
        violations += check_backslash_n(path, block_lines)
        violations += check_unquoted_special_chars(path, block_lines)
        violations += check_broken_arrow_targets(path, block_lines)
    return violations


def main(paths):
    all_violations = []
    for p in paths:
        all_violations.extend(lint_file(p))
    for filename, lineno, rule, message in all_violations:
        print(f"{filename}:{lineno}: [{rule}] {message}")
    return 1 if all_violations else 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
