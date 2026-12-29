#!/usr/bin/env python3
"""Split the files of a review into vertical slices that fit a token budget.

Usage: plan-slices.py [--budget TOKENS] [--root DIR]  < paths
Input: one path per line, relative to --root (text after a tab is ignored).
The files are read from --root: this gives their size as a reviewer reads them (the whole
file, not the diff), their line count and their last line. Output: JSON on stdout.
Progress and warnings go to stderr.

A slice follows behavior, not file type: files that depend on each other stay together
(a module with its tests, its same-package siblings and the documents that name it).
Links are resolved by directory: a name that matches several files links to the nearest
one, and to none when two are equally near. Related files that land in another slice are
listed as `context` of the slice. Generated, vendored and lock files are listed under
`excluded`. Files that cannot be read are listed under `unreadable`: they get no content
links and no line count, so the caller must fix --root or review them another way.
Tokens are estimated as bytes / 4. A file larger than the budget gets a slice of its own,
flagged `oversize`.
"""

from __future__ import annotations

import argparse
import json
import logging
import math
import os
import re
import sys
from urllib.parse import quote
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import PurePosixPath

log = logging.getLogger("plan-slices")
Edges = set[tuple[str, str]]  # pairs of related file paths
DEFAULT_BUDGET_TOKENS = 200_000
BYTES_PER_TOKEN = 4
LAST_LINE_CHARS = 40
BINARY_SNIFF_BYTES = 8000
MIN_NAME_LENGTH = (
    4  # shorter file names are too common in prose to count as a reference
)
KINDS = {
    ".go": "go",
    ".py": "python",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".js": "typescript",
    ".mts": "typescript",
    ".cts": "typescript",
    ".sc": "scala",
    ".htm": "html",
    ".scss": "css",
    ".sass": "css",
    ".less": "css",
    ".scala": "scala",
    ".html": "html",
    ".css": "css",
    ".md": "docs",
    ".mdx": "docs",
    ".txt": "docs",
    ".rst": "docs",
    ".adoc": "docs",
}
TS_EXTENSIONS = (
    ".ts",
    ".tsx",
    ".mts",
    ".cts",
    ".js",
    "/index.ts",
    "/index.tsx",
    "/index.js",
)
EXCLUDED = (
    (
        re.compile(r"(^|/)(vendor|node_modules|dist|__snapshots__)/"),
        "vendored or built",
    ),
    (
        re.compile(
            r"(^|/)(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|go\.sum|poetry\.lock|uv\.lock|Cargo\.lock)$"
        ),
        "lock file",
    ),
    (
        re.compile(
            r"\.(lock|snap|min\.js|min\.css)$|\.pb\.go$|_generated\.|\.gen\.go$"
        ),
        "generated",
    ),
)
TEST_NAME = re.compile(r"^(test_(?P<a>.+)|(?P<b>.+)_test|(?P<c>.+)\.(test|spec))$")
PY_FROM = re.compile(
    r"^\s*from\s+(\.*[\w.]*)\s+import\s+(?:\(([^)]*)\)|([^\n#]*))", re.M
)
PY_IMPORT = re.compile(r"^\s*import\s+([^\n#]+)", re.M)
TS_IMPORT = re.compile(
    r"""(?:\bfrom\s+|\bimport\s*\(?\s*|\brequire\s*\(\s*)['"](\.[^'"]+)['"]"""
)
FILE_NAME_TOKEN = re.compile(r"(?<![\w.-])([\w-]+(?:\.[\w-]+)+)(?![\w-])")


@dataclass(frozen=True)
class Entry:
    path: str
    bytes: int
    lines: int | None = None  # None: the file could not be read
    last_line: str | None = None
    binary: bool = False  # contains a NUL byte: not reviewable as text
    reason: str | None = None  # why the file is unreadable

    @property
    def tokens(self) -> int:
        return math.ceil(self.bytes / BYTES_PER_TOKEN)

    @property
    def kind(self) -> str:
        return KINDS.get(os.path.splitext(self.path)[1].lower(), "other")

    @property
    def stem(self) -> str:
        return PurePosixPath(self.path).stem

    @property
    def directory(self) -> str:
        return str(PurePosixPath(self.path).parent)


@dataclass(frozen=True)
class Links:
    """Related files. Strong: test and subject, same package, imports. Weak: a document naming a file."""

    strong: Edges
    weak: Edges


@dataclass
class Index:
    """Lookups that avoid comparing every pair of files (names with spaces are still searched one by one)."""

    by_path: dict[str, Entry]
    by_dir: dict[str, list[Entry]]
    by_stem: dict[tuple[str, str], list[Entry]]
    by_stem_any: dict[str, list[Entry]]  # same stem, any kind: a `x.bats` tests `x.py`
    by_name: dict[str, list[Entry]]
    special_names: list[
        str
    ]  # file names with spaces or other characters a token regex misses

    @classmethod
    def build(cls, entries: list[Entry]) -> "Index":
        index = cls({}, {}, {}, {}, {}, [])
        for e in entries:
            index.by_path[e.path] = e
            index.by_dir.setdefault(e.directory, []).append(e)
            index.by_stem.setdefault((e.kind, e.stem), []).append(e)
            index.by_stem_any.setdefault(e.stem, []).append(e)
            index.by_name.setdefault(os.path.basename(e.path), []).append(e)
        index.special_names = [
            n
            for n in index.by_name
            if len(n) >= MIN_NAME_LENGTH and not re.fullmatch(r"[\w.-]+", n)
        ]
        return index


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stderr)
    args = parse_args()
    paths, excluded = exclude_by_path(read_paths(sys.stdin))
    loaded = [load(path, args.root) for path in paths]
    excluded += [{"path": e.path, "reason": "binary"} for e, _ in loaded if e.binary]
    kept = [e for e, _ in loaded if not e.binary]
    texts = {e.path: text for e, text in loaded}
    unreadable = sorted((e for e in kept if e.lines is None), key=lambda e: e.path)
    if unreadable:
        log.warning(
            "UNREADABLE %d of %d files under %s: %s",
            len(unreadable),
            len(kept),
            args.root,
            ", ".join(e.path for e in unreadable[:5]),
        )
    links = find_edges(kept, texts)
    slices = plan(kept, links, args.budget)
    log.info(
        "%d files, %d excluded, %d links, %d slices (budget %d tokens)",
        len(kept),
        len(excluded),
        len(links.strong | links.weak),
        len(slices),
        args.budget,
    )
    result = {
        "budget": args.budget,
        "slices": slices,
        "excluded": excluded,
        "unreadable": [{"path": e.path, "reason": e.reason} for e in unreadable],
    }
    json.dump(result, sys.stdout, indent=1)
    print()
    return 0


# --- planning (pure) ----------------------------------------------------------


def plan(entries: list[Entry], links: "Links", budget: int) -> list[dict]:
    """Cluster by links, then pack the clusters in path order."""
    all_edges = links.strong | links.weak
    items = [
        part
        for cluster in components(entries, all_edges)
        for part in split_oversized(cluster, links.strong, budget)
    ]
    bins = next_fit(sorted(items, key=lambda files: files[0].path), budget)
    owner = {e.path: i for i, files in enumerate(bins) for e in files}
    by_path = {e.path: e for e in entries}
    return [
        describe(files, i, len(bins), all_edges, owner, by_path, budget)
        for i, files in enumerate(bins)
    ]


def components(entries: list[Entry], edges: Edges) -> list[list[Entry]]:
    parent = {e.path: e.path for e in entries}

    def find(p: str) -> str:
        while parent[p] != p:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p

    for a, b in edges:
        parent[find(a)] = find(b)
    groups: dict[str, list[Entry]] = {}
    for e in sorted(entries, key=lambda e: e.path):
        groups.setdefault(find(e.path), []).append(e)
    return list(groups.values())


def split_oversized(
    cluster: list[Entry], strong: Edges, budget: int
) -> list[list[Entry]]:
    """A cluster over the budget loses its weak links (document mentions) first: it is cut into
    the groups held together by strong links (test and subject, package, imports). A group still
    over the budget is cut by directory, and by file only inside a directory over the budget."""
    if sum(e.tokens for e in cluster) <= budget:
        return [cluster]
    items = []
    paths = {e.path for e in cluster}
    inside = {(a, b) for a, b in strong if a in paths and b in paths}
    for group in components(cluster, inside):
        items += (
            [group]
            if sum(e.tokens for e in group) <= budget
            else by_directory(group, budget)
        )
    return next_fit(sorted(items, key=lambda files: files[0].path), budget)


def by_directory(group: list[Entry], budget: int) -> list[list[Entry]]:
    by_dir: dict[str, list[Entry]] = {}
    for e in group:
        by_dir.setdefault(e.directory, []).append(e)
    items = []
    for _, files in sorted(by_dir.items()):
        fits = sum(e.tokens for e in files) <= budget
        items += [files] if fits else [[e] for e in files]
    return items


def next_fit(items: list[list[Entry]], budget: int) -> list[list[Entry]]:
    """Fill a bin until the next item does not fit. An item over the budget is alone."""
    bins: list[list[Entry]] = []
    used = 0
    for item in items:
        tokens = sum(e.tokens for e in item)
        if not bins or used + tokens > budget:
            bins.append([])
            used = 0
        bins[-1].extend(item)
        used += tokens
    return bins


def describe(
    files: list[Entry],
    index: int,
    count: int,
    edges,
    owner: dict[str, int],
    by_path: dict[str, Entry],
    budget: int,
) -> dict:
    tokens = sum(e.tokens for e in files)
    context = sorted(related_elsewhere(files, index, edges, owner))
    return {
        "name": slice_name(files, index, count),
        "kinds": sorted({e.kind for e in files}),
        "est_tokens": tokens,
        "oversize": tokens > budget,
        "files": [entry_dict(e) for e in files],
        "context": [entry_dict(by_path[p]) for p in context],
        "manifest": manifest(files),
        "context_manifest": manifest([by_path[p] for p in context]),
    }


def related_elsewhere(
    files: list[Entry], index: int, edges, owner: dict[str, int]
) -> set[str]:
    mine = {e.path for e in files}
    other = set()
    for a, b in edges:
        if a in mine and owner[b] != index:
            other.add(b)
        if b in mine and owner[a] != index:
            other.add(a)
    return other


def slice_name(files: list[Entry], index: int, count: int) -> str:
    dirs = sorted({e.directory for e in files})
    base = dirs[0] if len(dirs) == 1 else f"{common_dir(dirs)} (+{len(dirs)} dirs)"
    return base if count == 1 else f"{index + 1}/{count} {base}"


def common_dir(dirs: list[str]) -> str:
    """The directory above all `dirs`; "." when there is none (absolute and relative paths mix)."""
    try:
        return os.path.commonpath(dirs) or "."
    except ValueError:
        return "."


def entry_dict(e: Entry) -> dict:
    return {
        "path": e.path,
        "bytes": e.bytes,
        "lines": e.lines,
        "last_line": e.last_line,
        "est_tokens": e.tokens,
    }


def manifest(files: list[Entry]) -> str:
    return "\n".join(
        f"- {e.path} ({'unreadable' if e.lines is None else f'{e.lines} lines'}, {e.bytes} bytes, ~{e.tokens} tokens)"
        for e in files
    )


def exclude_by_path(paths: list[str]) -> tuple[list[str], list[dict]]:
    """Drop generated, vendored and lock files by name, before they are read."""
    kept, excluded = [], []
    for path in paths:
        reason = next((why for pattern, why in EXCLUDED if pattern.search(path)), None)
        if reason:
            excluded.append({"path": path, "reason": reason})
        else:
            kept.append(path)
    return kept, excluded


# --- links between files (resolved by directory) ------------------------------


def find_edges(entries: list[Entry], texts: dict[str, str | None]) -> Links:
    """Related files: same Go package, test and subject, imports (strong), document mentions (weak)."""
    index = Index.build(entries)
    strong = same_package_edges(index) | test_edges(entries, index)
    weak: Edges = set()
    for e in entries:
        text = texts.get(e.path)
        if text is None:
            continue
        strong |= import_edges(e, text, index)
        if e.kind == "docs":
            weak |= doc_edges(e, text, index)
    return Links(strong, weak)


def same_package_edges(index: Index) -> Edges:
    edges = set()
    for files in index.by_dir.values():
        go = [e.path for e in files if e.kind == "go"]
        edges |= {(a, b) for a, b in zip(go, go[1:])}
    return edges


def test_edges(entries: list[Entry], index: Index) -> Edges:
    edges = set()
    for e in entries:
        subject = test_subject(e)
        if subject is None:
            continue
        candidates = [
            c for c in subjects_named(subject, e, index) if test_subject(c) is None
        ]
        edges |= {(e.path, c.path) for c in nearest(candidates, e.directory)}
    return edges


def subjects_named(subject: str, test: Entry, index: Index) -> list[Entry]:
    """Files a test may cover: same kind, or for a shell test (`x.bats`) any code file of that name."""
    if test.path.endswith(".bats"):
        return [
            c
            for c in index.by_stem_any.get(subject, [])
            if c.kind != "docs" and not c.path.endswith(".bats")
        ]
    return index.by_stem.get((test.kind, subject), [])


def test_subject(e: Entry) -> str | None:
    """The stem a test file is named after, or None when it is not a test file."""
    if e.path.endswith(".bats"):
        return e.stem
    m = TEST_NAME.match(e.stem)
    return next((g for g in m.group("a", "b", "c") if g), None) if m else None


def nearest(candidates: list[Entry], directory: str) -> list[Entry]:
    """The candidate closest to `directory`. Two equally close candidates are ambiguous: none."""
    if len(candidates) <= 1:
        return candidates
    scored = [(shared_depth(c.directory, directory), c) for c in candidates]
    best = max(score for score, _ in scored)
    top = [c for score, c in scored if score == best]
    return top if len(top) == 1 else []


def shared_depth(a: str, b: str) -> int:
    depth = 0
    for x, y in zip(PurePosixPath(a).parts, PurePosixPath(b).parts):
        if x != y:
            break
        depth += 1
    return depth


def import_edges(e: Entry, text: str, index: Index) -> Edges:
    if e.kind == "python":
        targets = [
            t for name in python_modules(text) for t in resolve_python(name, e, index)
        ]
    elif e.kind == "typescript":
        targets = [
            t
            for spec in TS_IMPORT.findall(text)
            for t in resolve_typescript(spec, e, index)
        ]
    else:
        return set()
    return {(e.path, t.path) for t in targets if t.path != e.path}


def python_modules(text: str) -> list[str]:
    """Module names imported by a Python source.

    `import a, b` gives `a` and `b`. `from pkg import m` gives `pkg` and `pkg.m` (`m` may be a
    module of the package). `from . import a, b` gives `.a` and `.b`.
    """
    names = [n for chunk in PY_IMPORT.findall(text) for n in imported_names(chunk)]
    for module, in_parens, plain in PY_FROM.findall(text):
        imported = imported_names(in_parens or plain)
        if set(module) == {"."}:
            names += [module + n for n in imported]
        elif module:
            names += [module] + [f"{module}.{n}" for n in imported]
    return names


def imported_names(chunk: str) -> list[str]:
    """Names after `import`, without aliases: `a, b as c` gives `a` and `b`."""
    tokens = re.split(r"[,\s]+", chunk.strip())
    return [
        t
        for i, t in enumerate(tokens)
        if t and t != "as" and not (i and tokens[i - 1] == "as")
    ]


def resolve_python(module: str, importer: Entry, index: Index) -> list[Entry]:
    dots = len(module) - len(module.lstrip("."))
    parts = module.lstrip(".").split(".")
    modules = [
        c
        for c in index.by_stem.get(("python", parts[-1]), [])
        if ends_with_path(c.path, "/".join(parts) + ".py")
    ]
    packages = [
        c
        for c in index.by_stem.get(("python", "__init__"), [])
        if ends_with_path(c.directory, "/".join(parts))
    ]
    if dots:  # relative import: one dot is the importer's directory, each more goes one level up
        base = parent_dir(importer.directory, dots - 1)
        wanted = {
            os.path.normpath(os.path.join(base, "/".join(parts) + ".py")),
            os.path.normpath(os.path.join(base, *parts, "__init__.py")),
        }
        return [c for c in modules + packages if c.path in wanted]
    candidates = modules + packages
    if (
        len(parts) == 1
    ):  # a bare name (`import json`) may be a library: only nearby files count
        candidates = [c for c in candidates if on_import_path(import_root(c), importer)]
    return nearest(candidates, importer.directory)


def ends_with_path(path: str, suffix: str) -> bool:
    return path == suffix or path.endswith("/" + suffix)


def import_root(candidate: Entry) -> str:
    """The directory an import of this module starts from: its own directory, or the parent of a package."""
    return (
        parent_dir(candidate.directory, 1)
        if candidate.stem == "__init__"
        else candidate.directory
    )


def on_import_path(root: str, importer: Entry) -> bool:
    """Python finds a bare module in the project root or in a directory the importer sits in or under."""
    return (
        root == "."
        or importer.directory == root
        or importer.directory.startswith(root + "/")
    )


def parent_dir(directory: str, levels: int) -> str:
    path = PurePosixPath(directory)
    for _ in range(levels):
        path = path.parent
    return str(path)


def resolve_typescript(spec: str, importer: Entry, index: Index) -> list[Entry]:
    base = os.path.normpath(os.path.join(importer.directory, spec))
    base = re.sub(
        r"\.(m|c)?jsx?$", "", base
    )  # ESM TypeScript imports `./b.js` for `b.ts`
    found = [
        index.by_path[base + ext]
        for ext in ("",) + TS_EXTENSIONS
        if base + ext in index.by_path
    ]
    return found[:1]


def doc_edges(doc: Entry, text: str, index: Index) -> Edges:
    """A document is linked to the files whose file name it mentions (the nearest one for a shared name)."""
    names = {t for t in FILE_NAME_TOKEN.findall(text) if len(t) >= MIN_NAME_LENGTH}
    names |= {n for n in index.special_names if n in text or quote(n) in text}
    edges = set()
    for name in names:
        candidates = [c for c in index.by_name.get(name, []) if c.path != doc.path]
        edges |= {(doc.path, c.path) for c in nearest(candidates, doc.directory)}
    return edges


# --- input and arguments ------------------------------------------------------


def read_paths(lines: Iterable[str]) -> list[str]:
    """One path per line. Anything after a tab (for example a status column) is ignored."""
    return [line.split("\t")[0].rstrip("\n") for line in lines if line.strip()]


def load(path: str, root: str) -> tuple[Entry, str | None]:
    """Measure a file from disk: size, line count and last line. An unreadable file has no line count."""
    full = os.path.realpath(os.path.join(root, path))
    if not inside(
        full, os.path.realpath(root)
    ):  # a symlink or absolute path out of the checkout
        return Entry(path, 0, reason="outside the checkout"), None
    try:
        with open(full, "rb") as f:
            data = f.read()
    except OSError as err:
        return Entry(path, 0, reason=err.strerror or type(err).__name__), None
    if b"\0" in data[:BINARY_SNIFF_BYTES]:
        return Entry(path, len(data), binary=True), None
    text = data.decode("utf-8", errors="replace")
    return Entry(path, len(data), count_lines(text), last_line(text)), text


def inside(path: str, root: str) -> bool:
    return path == root or path.startswith(root.rstrip("/") + "/")


def count_lines(text: str) -> int:
    """Lines as a reviewer's `Read` shows them: separated by \\n only (not form feeds or U+2028)."""
    return text.count("\n") + (0 if not text or text.endswith("\n") else 1)


def last_line(text: str) -> str:
    """The first characters of the last non-empty line, without trailing spaces (a reviewer that reached the end can quote it)."""
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    return lines[-1][:LAST_LINE_CHARS].rstrip() if lines else ""


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument(
        "--budget",
        type=positive_int,
        default=DEFAULT_BUDGET_TOKENS,
        help="estimated tokens per slice",
    )
    p.add_argument(
        "--root", default=".", help="directory the input paths are relative to"
    )
    return p.parse_args()


def positive_int(text: str) -> int:
    value = int(text)
    if value <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return value


if __name__ == "__main__":
    sys.exit(main())
