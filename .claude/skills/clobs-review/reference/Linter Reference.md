# Linter Reference

Used by step 3 to run deterministic analysis before dispatching subagents. Run only when the trigger files are present in the detected scope.

| Language | Trigger files | Install | Check | Diff | Apply |
|---|---|---|---|---|---|
| Go | `.go`, `go.mod` | `brew install golangci-lint` | `golangci-lint run <dirs>` | `gofmt -d <files>` | `golangci-lint run --fix <dirs> && gofmt -w <files>` |
| Python | `.py`, `pyproject.toml`, `requirements.txt` | `brew install ruff` | `ruff check <dirs>` | `ruff format --diff <dirs>` | `ruff check --fix <dirs> && ruff format <dirs>` |
| TypeScript | `.ts`, `.tsx`, `.mts`, `tsconfig.json` | `npm install -g eslint prettier` | `eslint <files>` | `prettier --check <files>` | `eslint --fix <files> && prettier --write <files>` |
| Scala | `.scala`, `.sc`, `build.sbt` | `brew install scalafmt` | `scalafmt --check <files>` | `scalafmt --diff <files>` | `scalafmt <files>` |
| HTML | `.html`, `.htm` | `npm install -g htmlhint` | `htmlhint <files>` | N/A | N/A |
| CSS | `.css`, `.scss`, `.sass`, `.less` | `npm install -g stylelint` | `stylelint <files>` | N/A | `stylelint --fix <files>` |
| Markdown | `.md`, `.mdx` | `brew install markdownlint-cli2` | `markdownlint-cli2 <files>` | N/A | `markdownlint-cli2 --fix <files>` |
| Mermaid (in Markdown) | `.md`, `.mdx` containing ` ```mermaid ` | *(built-in — Python 3 only)* | `python3 .claude/skills/clobs-review/scripts/mermaid-lint.py <files>` | N/A | N/A |

**Mermaid linter checks (no install required — built-in Python 3 script):**

| Rule | What it catches |
|---|---|
| `mermaid-newline` | Literal `\n` inside a node label — renders as the two characters `\n` on GitHub; use `<br/>` instead |
| `mermaid-unquoted-label` | Label containing `(`, `)`, `{`, `}`, `\|`, or `,` without surrounding `["..."]` quotes — breaks mermaid parsing |
| `mermaid-undefined-node` | Arrow source or target that is never defined as a node in `flowchart`/`graph` diagrams |

**Install fallbacks (non-macOS):**
- Go: `go install github.com/golangci/golangci-lint/cmd/golangci-lint@latest`
- Python: `pip install ruff` or `uv tool install ruff`
- Scala: `cs install scalafmt` (requires [Coursier](https://get-coursier.io))

**Config-dependent linters** — check for a project config file before running. If absent, write a temp config to `/tmp/clobs-<linter>-default.<ext>` and pass it via `--config`. Annotate each finding with `[default config]` so reviewers know no project-specific rules were applied.

| Linter | Config files | Default temp config to write | Command |
|---|---|---|---|
| eslint | `.eslintrc`, `.eslintrc.json`, `.eslintrc.js`, `.eslintrc.cjs`, `eslint.config.*` | `/tmp/clobs-eslint-default.config.mjs` — see content below | `eslint --config /tmp/clobs-eslint-default.config.mjs <files>` |
| stylelint | `.stylelintrc`, `.stylelintrc.json`, `.stylelintrc.js`, `stylelint.config.*` | `/tmp/clobs-stylelint-default.json` — see content below | `stylelint --config /tmp/clobs-stylelint-default.json <files>` |
| scalafmt | `.scalafmt.conf` | `/tmp/clobs-scalafmt-default.conf` — see content below | `scalafmt --config /tmp/clobs-scalafmt-default.conf --check <files>` |
| markdownlint-cli2 | `.markdownlint.json`, `.markdownlint.jsonc`, `.markdownlint-cli2.jsonc` | `/tmp/clobs-markdownlint-default.json` — see content below | `markdownlint-cli2 --config /tmp/clobs-markdownlint-default.json <files>` |

**`/tmp/clobs-eslint-default.config.mjs`:**
```js
export default [{
  files: ["**/*.{js,mjs,cjs,ts,tsx,mts,cts}"],
  rules: {
    "no-undef": "warn",
    "no-unused-vars": "warn",
    "eqeqeq": "warn",
    "no-var": "warn",
    "no-eval": "error",
    "no-implied-eval": "error"
  }
}];
```

**Note:** the default config uses ESLint's built-in JS parser. TypeScript files that contain type annotations (`: Type`, `as Type`, generics) will produce a parse error instead of rule findings. Only JS-compatible syntax in `.ts` files is analysed. For full TypeScript support a project config with `@typescript-eslint/parser` is required.

**`/tmp/clobs-stylelint-default.json`:**
```json
{
  "rules": {
    "color-no-invalid-hex": true,
    "declaration-block-no-duplicate-properties": true,
    "no-duplicate-selectors": true,
    "no-empty-source": true,
    "shorthand-property-no-redundant-values": true
  }
}
```

**`/tmp/clobs-scalafmt-default.conf`:**
```
version = 3.8.3
runner.dialect = scala213
indent.main = 2
maxColumn = 100
```

**`/tmp/clobs-markdownlint-default.json`:**
```json
{
  "default": false,
  "MD009": true,
  "MD010": true,
  "MD011": true,
  "MD012": true,
  "MD022": true,
  "MD025": true,
  "MD034": true,
  "MD042": true,
  "MD047": true
}
```

Rule summary: trailing spaces (MD009), hard tabs (MD010), reversed link syntax (MD011), multiple consecutive blank lines (MD012), blank lines around headings (MD022), single top-level heading (MD025), bare URLs (MD034), empty links (MD042), single trailing newline (MD047). Line-length (MD013) is intentionally disabled — documentation files routinely exceed 80 columns.

**Fallback for `golangci-lint`**: if install fails, run `go vet ./...` + `gofmt -l <files>` instead and note the fallback.
**Fallback for `prettier`**: if not installed separately, skip the diff/apply prettier step and note it.
