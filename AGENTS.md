<!-- codebase-memory-mcp:start -->
# Codebase Knowledge Graph

This project uses `codebase-memory-mcp` as the primary tool for semantic code discovery and relationship analysis.

## Use the knowledge graph for semantic code questions

Prefer MCP graph tools when the task involves understanding code structure, symbols, relationships, or architecture.

Priority:

1. `search_graph` — discover functions, classes, methods, routes, variables, and other indexed symbols
2. `trace_path` — inspect callers, callees, and dependency paths
3. `get_code_snippet` — read the implementation of a known symbol
4. `query_graph` — perform complex structural queries
5. `get_architecture` — obtain high-level architectural context

Typical cases:

- Locate a class, method, service, handler, or route by semantic identity
- Determine where a function is called
- Trace dependencies or execution paths
- Understand relationships between components
- Inspect architecture before making structural changes

Do not use repository-wide text search first when the graph can answer the structural question directly.

## Use text search when the task is textual

Use `tgrep` instead of graph tools when searching for:

- Exact string literals
- Error messages
- UI text
- Configuration values
- File names or paths
- Comments
- Documentation
- Non-code files
- Generated code not represented reliably in the graph
- Textual occurrences where every match matters

If graph results are incomplete, stale, ambiguous, or insufficient, use `tgrep` to verify against the repository.
<!-- codebase-memory-mcp:end -->

# Repository text search

Use `tgrep` as the preferred repository-wide text and regex search tool.

Do not use `rg`, `grep`, `findstr`, `Select-String`, `Get-ChildItem -Recurse`, or equivalent recursive text-search commands when `tgrep` can perform the search.

## Conventions

For exact textual matches:

`tgrep -F -- "literal" .`

For surrounding context:

`tgrep -F -C 3 -- "literal" .`

For broad searches that may return many matches, identify matching files first:

`tgrep -l -- "pattern" .`

Use regex mode only when pattern matching is actually required:

`tgrep -- "class\s+\w+Service" .`

Always place `--` before the pattern.

Run repository-wide searches from the repository root unless a narrower scope is clearly appropriate.

## Fallback behavior

If `tgrep` cannot perform the required textual search because of an unsupported operation or execution failure, explain the reason before using another repository-wide search tool.
