# CLAUDE.md & GEMINI.md — Autonomous Engineering Rules for `sciforge`

## 1. Zero-Cost Post-Subscription Principle
- **CRITICAL**: Never add paid LLM API calls (Anthropic/OpenAI SDKs) into `src/sciforge/` runtime modules.
- All statistical optimization (`doe`), figure rendering (`fig`), HWP binary patching (`hwp`), and opportunity scanning (`radar`) must execute deterministically with **100% local Python + free public endpoints**.

## 2. Background Autonomous Development Loop
When invoked during exam season via:
```bash
claude -p "Implement the next unchecked task in TASKS.md, run pytest, and commit."
```
1. Read `TASKS.md` and select the first `[ ]` item.
2. Implement clean, type-annotated Python under `src/sciforge/` and add unit tests under `tests/`.
3. Run `pytest` and verify 0 failures before committing.
4. Mark `[x]` in `TASKS.md` and commit with Conventional Commits (`feat:`, `fix:`, `test:`, `docs:`).
