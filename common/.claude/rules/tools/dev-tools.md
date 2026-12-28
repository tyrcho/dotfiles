# Development Tools & Commands

## Makefile First Approach

**CRITICAL**: Always check for Makefile before running commands.

### Workflow
1. Check: `ls -la Makefile`
2. View targets: `make help` or `grep '^[a-zA-Z_-]*:' Makefile`
3. Use Makefile target instead of direct commands

### Common Mappings
- ✅ `make build` instead of `npm run build`
- ✅ `make test` instead of `npm test`
- ✅ `make deploy` instead of custom deployment commands
- ✅ `make push` instead of `clasp push`

## Search Tools

### When to use each tool
1. **Explore agent**: Documentation, architecture, codebase structure, non-needle queries
2. **Grep/Glob**: Specific class/function names after narrowing scope

## MCP Servers

Authorized to use without requesting permission.
