# Global Instructions

Claude Code loads every file in `~/.claude/rules/` by itself. The links below are an index, relative to `~/.claude/`. An agent that does not load that folder opens the file it needs.

(source : https://github.com/forrestchang/andrej-karpathy-skills)

## General Guidelines

- Always complete the full scope of requested changes before stopping. If a task has multiple parts, confirm all are done before reporting completion.
- Every answer that reports work done links to its evidence: the doc, PR, commit, page or query that changed. Example: "Pushed as 9108893d0c" links the commit.
- When a rule already allows an action, do it and say so in the answer; do not ask. Ask only for decisions no rule covers.

## MCP & Integrations

- [mcp-integrations](rules/tools/mcp-integrations.md)

### Google Workspace MCP
- [Google Workspace MCP](rules/tools/Google%20Workspace%20MCP.md)

## Core Principles

1. **Think Before Coding**: State assumptions explicitly, surface tradeoffs, ask when unclear
2. **Simplicity First**: Minimum code that solves the problem - no speculative features
3. **Surgical Changes**: Touch only what's necessary, match existing style
4. **Goal-Driven**: Define success criteria, verify each step

## Code Quality

### Coding Style
- [coding-style](rules/code/coding-style.md)

### Software Architecture
- [Software Architecture](rules/code/Software%20Architecture.md)

### Claude Plugins
- [Claude Plugins](rules/code/Claude%20Plugins.md)

## Tool Guidelines

### Git & GitHub
- [git-workflows](rules/process/git-workflows.md)

### Development Tools
- [dev-tools](rules/tools/dev-tools.md)

### Worktree Isolation
- [Worktree Isolation](rules/tools/Worktree%20Isolation.md)

### Development Process
- [dev-process](rules/process/dev-process.md)

### Approval / Snapshot Tests
- [Approval Tests](rules/process/Approval%20Tests.md)

### Proactive Improvement Suggestions
- [Proactive Improvement Suggestions](rules/process/Proactive%20Improvement%20Suggestions.md)

## Writing & Communication

### Writing Style
- [writing-style](rules/writing-style.md)

## Visualization & Plotly

- [visualization](rules/tools/visualization.md)
